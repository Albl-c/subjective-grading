import json

from sqlalchemy.orm import Session, joinedload

from app.models.paper import Question
from app.models.submission import BatchStatus, GradingResult, Submission, SubmissionBatch
from app.models.user import User
from app.nlp.encoder import cosine_similarity, encode_text, embedding_from_json
from app.services.embedding_service import ensure_question_embedding
from app.services.score_mapping import similarity_to_score


class GradingEngineError(Exception):
    pass


def grade_one_submission(db: Session, submission: Submission) -> GradingResult | None:
    question = db.query(Question).filter(Question.id == submission.question_id).first()
    if not question:
        return None

    answer = (submission.answer_text or "").strip()
    full_score = float(question.full_score)

    if not answer:
        result = _upsert_result(
            db,
            submission,
            score=0.0,
            similarity=0.0,
            detail={"question_no": question.number, "empty": True},
            feedback="未作答",
        )
        submission.status = "graded"
        return result

    if not (question.reference_answer or "").strip():
        result = _upsert_result(
            db,
            submission,
            score=0.0,
            similarity=0.0,
            detail={"question_no": question.number, "no_reference": True},
            feedback="该题未配置标准答案，无法自动评阅（请先在「标准答案」页录入）",
        )
        submission.status = "graded"
        return result

    try:
        ensure_question_embedding(db, question)
        ref_vec = embedding_from_json(question.reference_embedding)
        if ref_vec is None:
            ref_list = encode_text(question.reference_answer or "")
            question.reference_embedding = json.dumps(ref_list)
            db.commit()
            ref_vec_list = ref_list
        else:
            ref_vec_list = ref_vec.tolist()

        ans_vec = encode_text(answer)
        sim = cosine_similarity(ans_vec, ref_vec_list)
    except Exception as exc:
        raise GradingEngineError(
            "评阅模型未就绪，请在虚拟环境中安装：pip install sentence-transformers numpy"
        ) from exc

    score = similarity_to_score(sim, full_score)
    feedback = _build_feedback(sim, score, full_score)

    result = _upsert_result(
        db,
        submission,
        score=score,
        similarity=round(sim, 4),
        detail={
            "question_no": question.number,
            "similarity": round(sim, 4),
            "full_score": full_score,
        },
        feedback=feedback,
    )
    submission.status = "graded"
    return result


def _build_feedback(sim: float, score: float, full_score: float) -> str:
    if sim >= 0.85:
        level = "与标准答案语义高度一致"
    elif sim >= 0.70:
        level = "基本覆盖要点，表述可更完整"
    elif sim >= 0.55:
        level = "部分相关，遗漏重要要点"
    else:
        level = "与标准答案相关性较低，建议复核"
    return f"{level}（相似度 {sim:.2f}，得分 {score}/{full_score}）"


def _upsert_result(
    db: Session,
    submission: Submission,
    score: float,
    similarity: float,
    detail: dict,
    feedback: str,
) -> GradingResult:
    existing = (
        db.query(GradingResult).filter(GradingResult.submission_id == submission.id).first()
    )
    if existing:
        existing.score = score
        existing.overall_similarity = similarity
        existing.detail_json = json.dumps(detail, ensure_ascii=False)
        existing.feedback = feedback
        result = existing
    else:
        result = GradingResult(
            submission_id=submission.id,
            score=score,
            overall_similarity=similarity,
            detail_json=json.dumps(detail, ensure_ascii=False),
            feedback=feedback,
        )
        db.add(result)
    return result


def grade_paper(db: Session, paper_id: int) -> dict:
    submissions = (
        db.query(Submission)
        .join(SubmissionBatch, Submission.batch_id == SubmissionBatch.id)
        .filter(
            SubmissionBatch.paper_id == paper_id,
            Submission.status.in_(("text_ready", "empty", "graded")),
        )
        .all()
    )

    from app.services.embedding_service import ensure_paper_embeddings

    ensure_paper_embeddings(db, paper_id)

    graded = 0
    errors: list[str] = []
    for sub in submissions:
        try:
            grade_one_submission(db, sub)
            graded += 1
        except GradingEngineError as exc:
            raise exc
        except Exception as exc:
            errors.append(str(exc))

    batches = db.query(SubmissionBatch).filter(SubmissionBatch.paper_id == paper_id).all()
    for b in batches:
        b.status = BatchStatus.graded

    db.commit()
    return {"paper_id": paper_id, "graded_count": graded, "errors": errors}


def list_paper_results(db: Session, paper_id: int) -> dict:
    from app.models.paper import ExamPaper

    paper = db.query(ExamPaper).filter(ExamPaper.id == paper_id).first()
    paper_questions = (
        db.query(Question)
        .filter(Question.paper_id == paper_id)
        .order_by(Question.number)
        .all()
    )
    configured_total = float(paper.total_score) if paper and paper.total_score else 100.0
    sum_scores = round(sum(float(q.full_score) for q in paper_questions), 2)
    paper_max_score = configured_total if paper_questions else configured_total
    if abs(sum_scores - configured_total) > 0.01 and paper_questions:
        paper_max_score = sum_scores

    batches = (
        db.query(SubmissionBatch)
        .options(
            joinedload(SubmissionBatch.user),
            joinedload(SubmissionBatch.submissions).joinedload(Submission.question),
            joinedload(SubmissionBatch.submissions).joinedload(Submission.grading_result),
        )
        .filter(SubmissionBatch.paper_id == paper_id)
        .all()
    )

    students = []
    any_graded = False

    for batch in batches:
        user: User = batch.user
        sub_by_qid = {s.question_id: s for s in batch.submissions}
        items = []
        earned = 0.0
        student_graded = True

        for q in paper_questions:
            sub = sub_by_qid.get(q.id)
            fs = float(q.full_score)
            if not sub:
                items.append(
                    {
                        "submission_id": None,
                        "question_no": q.number,
                        "question_stem": q.stem,
                        "answer_preview": "",
                        "score": 0.0,
                        "full_score": fs,
                        "similarity": 0.0,
                        "feedback": "未提交该题，按 0 分计",
                        "status": "missing",
                        "graded": True,
                    }
                )
                continue

            gr = sub.grading_result
            if gr:
                any_graded = True
            else:
                student_graded = False

            sc = float(gr.score) if gr else 0.0
            earned += sc
            items.append(
                {
                    "submission_id": sub.id,
                    "question_no": q.number,
                    "question_stem": q.stem,
                    "answer_preview": (sub.answer_text[:120] + "…")
                    if len(sub.answer_text or "") > 120
                    else (sub.answer_text or ""),
                    "score": sc,
                    "full_score": fs,
                    "similarity": gr.overall_similarity if gr else None,
                    "feedback": gr.feedback if gr else "尚未评阅",
                    "status": sub.status,
                    "graded": gr is not None,
                }
            )

        students.append(
            {
                "user_id": user.id,
                "student_no": user.student_no,
                "student_name": user.name,
                "batch_id": batch.id,
                "earned_score": round(earned, 2),
                "paper_full_score": paper_max_score,
                "is_graded": student_graded,
                "items": items,
            }
        )

    students.sort(key=lambda r: r["student_no"] or "")
    return {
        "paper_id": paper_id,
        "paper_full_score": paper_max_score,
        "has_any_grading": any_graded,
        "grading_basis": (
            "将学生答案与教师标准答案分别编码为句向量（BGE-small-zh），"
            "计算余弦相似度，再按相似度区间映射为各题得分；总分为各题得分之和。"
        ),
        "students": students,
    }
