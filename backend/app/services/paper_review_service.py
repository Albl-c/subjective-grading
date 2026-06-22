from sqlalchemy.orm import Session

from app.models.paper import ExamPaper, Question
from app.models.submission import Submission
from app.schemas.paper import PaperCreateReview, PaperUpdateReview, QuestionDraft
from app.services.embedding_service import ensure_question_embedding
from app.services.score_utils import distribute_scores


def _validate_questions(questions: list[QuestionDraft]) -> None:
    if not questions:
        raise ValueError("请至少添加一道题目")
    for q in questions:
        num = (q.number or "").strip() or "?"
        if not (q.stem or "").strip():
            raise ValueError(f"题号 {num} 缺少题干")
        if not (q.reference_answer or "").strip():
            raise ValueError(f"题号 {num} 缺少标准答案")
        if q.full_score is not None and float(q.full_score) <= 0:
            raise ValueError(f"题号 {num} 满分须大于 0")


def _sum_question_scores(questions: list[QuestionDraft]) -> float:
    return round(sum(float(q.full_score or 0) for q in questions), 2)


def _apply_scores(questions: list[QuestionDraft], total_score: float) -> list[QuestionDraft]:
    if not questions:
        return questions
    distributed = distribute_scores(total_score, len(questions))
    result = []
    for i, q in enumerate(questions):
        score = q.full_score if q.full_score is not None else distributed[i]
        result.append(
            QuestionDraft(
                number=q.number,
                stem=q.stem,
                reference_answer=q.reference_answer,
                full_score=score,
            )
        )
    return result


def _refresh_embeddings(db: Session, paper: ExamPaper) -> None:
    """评阅时再计算向量；保存失败不因模型下载中断。"""
    for q in paper.questions:
        if not (q.reference_answer or "").strip():
            continue
        try:
            ensure_question_embedding(db, q)
        except Exception:
            q.reference_embedding = None


def create_paper_review(db: Session, body: PaperCreateReview, creator_id: int) -> ExamPaper:
    _validate_questions(body.questions)
    drafts = _apply_scores(body.questions, body.total_score)
    effective_total = _sum_question_scores(drafts)
    paper = ExamPaper(
        title=body.title,
        total_score=effective_total,
        description=body.description,
        created_by=creator_id,
    )
    db.add(paper)
    db.flush()
    for d in drafts:
        q = Question(
            paper_id=paper.id,
            number=d.number.strip(),
            stem=d.stem.strip(),
            full_score=float(d.full_score or 0),
            reference_answer=(d.reference_answer or "").strip() or None,
        )
        db.add(q)
    db.commit()
    db.refresh(paper)
    _refresh_embeddings(db, paper)
    return paper


def _upsert_questions(
    db: Session, paper: ExamPaper, drafts: list[QuestionDraft]
) -> None:
    existing_list = db.query(Question).filter(Question.paper_id == paper.id).all()
    existing = {q.number: q for q in existing_list}
    incoming_numbers = {d.number.strip() for d in drafts}

    for num, q in list(existing.items()):
        if num not in incoming_numbers:
            has_sub = (
                db.query(Submission).filter(Submission.question_id == q.id).first() is not None
            )
            if has_sub:
                raise ValueError(f"题号 {num} 已有学生答卷，无法删除，请保留该题或先清理导入数据")
            db.delete(q)

    for d in drafts:
        num = d.number.strip()
        ref = (d.reference_answer or "").strip() or None
        fs = float(d.full_score or 0)
        if num in existing:
            q = existing[num]
            if (q.reference_answer or "").strip() != (ref or ""):
                q.reference_embedding = None
            q.stem = d.stem.strip()
            q.full_score = fs
            q.reference_answer = ref
        else:
            db.add(
                Question(
                    paper_id=paper.id,
                    number=num,
                    stem=d.stem.strip(),
                    full_score=fs,
                    reference_answer=ref,
                )
            )


def update_paper_review(db: Session, paper: ExamPaper, body: PaperUpdateReview) -> ExamPaper:
    if body.title is not None:
        paper.title = body.title
    if body.total_score is not None:
        paper.total_score = body.total_score
    if body.description is not None:
        paper.description = body.description

    if body.questions is not None:
        _validate_questions(body.questions)
        total = body.total_score if body.total_score is not None else float(paper.total_score)
        drafts = _apply_scores(body.questions, total)
        paper.total_score = _sum_question_scores(drafts)
        db.refresh(paper, ["questions"])
        _upsert_questions(db, paper, drafts)

    db.commit()
    db.refresh(paper)
    _refresh_embeddings(db, paper)
    return paper


def redistribute_paper_scores(db: Session, paper: ExamPaper) -> ExamPaper:
    questions = (
        db.query(Question).filter(Question.paper_id == paper.id).order_by(Question.number).all()
    )
    if not questions:
        return paper
    scores = distribute_scores(float(paper.total_score), len(questions))
    for q, sc in zip(questions, scores):
        q.full_score = sc
    db.commit()
    db.refresh(paper)
    return paper
