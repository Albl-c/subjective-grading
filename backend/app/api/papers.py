import os
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import require_teacher
from app.database import get_db
from app.models.paper import Question
from app.models.user import User
from app.schemas.paper import (
    PaperCreate,
    PaperCreateReview,
    PaperOut,
    PaperUpdateReview,
    QuestionCreate,
    QuestionOut,
    QuestionUpdate,
    PaperSpecParseResult,
    StandardAnswerParseResult,
    StandardAnswerUploadResult,
)
from app.nlp.docx_parser import parse_answer_docx
from app.nlp.exceptions import DocxParseError
from app.nlp.paper_spec_parser import parse_paper_spec_docx
from app.services.embedding_service import ensure_question_embedding
from app.services.paper_access import get_paper_for_user, list_papers_for_user
from app.services.paper_review_service import (
    create_paper_review,
    redistribute_paper_scores,
    update_paper_review,
)
from app.services.score_utils import distribute_scores
from app.services.standard_answer_service import (
    apply_standard_answers_from_docx,
    save_upload_to_temp,
)

router = APIRouter(prefix="/papers", tags=["试卷"])


def _question_out(q: Question) -> QuestionOut:
    out = QuestionOut.model_validate(q)
    out.has_reference = bool((q.reference_answer or "").strip())
    return out


def _paper_out(p) -> PaperOut:
    out = PaperOut.model_validate(p)
    out.total_score = float(getattr(p, "total_score", None) or 100.0)
    out.questions = [_question_out(q) for q in p.questions]
    out.paper_full_score = round(sum(float(q.full_score) for q in p.questions), 2)
    return out


@router.get("", response_model=list[PaperOut])
def list_papers(db: Session = Depends(get_db), user: User = Depends(require_teacher)):
    papers = list_papers_for_user(db, user)
    return [_paper_out(p) for p in papers]


@router.post("/create-review", response_model=PaperOut)
def create_review_paper(
    body: PaperCreateReview,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    try:
        paper = create_paper_review(db, body, user.id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return _paper_out(paper)


@router.put("/{paper_id}/review", response_model=PaperOut)
def update_review_paper(
    paper_id: int,
    body: PaperUpdateReview,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    paper = get_paper_for_user(db, paper_id, user)
    try:
        paper = update_paper_review(db, paper, body)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return _paper_out(paper)


@router.post("/{paper_id}/redistribute-scores", response_model=PaperOut)
def redistribute_scores(
    paper_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    paper = get_paper_for_user(db, paper_id, user)
    paper = redistribute_paper_scores(db, paper)
    return _paper_out(paper)


@router.get("/score-preview")
def preview_score_distribution(
    total_score: float = 100.0,
    count: int = 1,
    _: User = Depends(require_teacher),
):
    if count < 1:
        raise HTTPException(400, "题目数量至少为 1")
    return {"scores": distribute_scores(total_score, count)}


@router.post("", response_model=PaperOut)
def create_paper(
    body: PaperCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    from app.models.paper import ExamPaper

    paper = ExamPaper(title=body.title, description=body.description, created_by=user.id)
    db.add(paper)
    db.commit()
    db.refresh(paper)
    return _paper_out(paper)


@router.get("/{paper_id}", response_model=PaperOut)
def get_paper(
    paper_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    paper = get_paper_for_user(db, paper_id, user)
    return _paper_out(paper)


@router.post("/{paper_id}/questions", response_model=QuestionOut)
def add_question(
    paper_id: int,
    body: QuestionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    get_paper_for_user(db, paper_id, user)
    q = Question(
        paper_id=paper_id,
        number=body.number,
        stem=body.stem,
        full_score=body.full_score,
        reference_answer=body.reference_answer,
    )
    db.add(q)
    db.commit()
    db.refresh(q)
    if q.reference_answer:
        ensure_question_embedding(db, q)
    return _question_out(q)


@router.put("/{paper_id}/questions/{question_id}", response_model=QuestionOut)
def update_question(
    paper_id: int,
    question_id: int,
    body: QuestionUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    get_paper_for_user(db, paper_id, user)
    q = (
        db.query(Question)
        .filter(Question.id == question_id, Question.paper_id == paper_id)
        .first()
    )
    if not q:
        raise HTTPException(404, "题目不存在")
    if body.stem is not None:
        q.stem = body.stem
    if body.full_score is not None:
        q.full_score = body.full_score
    if body.reference_answer is not None:
        q.reference_answer = body.reference_answer
        q.reference_embedding = None
    db.commit()
    db.refresh(q)
    if q.reference_answer:
        ensure_question_embedding(db, q)
    return _question_out(q)


@router.post("/parse-paper-spec", response_model=PaperSpecParseResult)
async def parse_paper_spec(
    file: UploadFile = File(...),
    _: User = Depends(require_teacher),
):
    """解析试卷规格 docx：总分、题号、题干、满分、标准答案。"""
    if not file.filename or not file.filename.lower().endswith(".docx"):
        raise HTTPException(400, "仅支持 .docx")
    tmp_path = await save_upload_to_temp(file)
    try:
        parsed = parse_paper_spec_docx(tmp_path)
    except DocxParseError as exc:
        raise HTTPException(400, str(exc)) from exc
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
    return PaperSpecParseResult(
        total_score=parsed.total_score,
        questions=[
            {
                "number": q.number,
                "stem": q.stem,
                "reference_answer": q.reference_answer,
                "full_score": q.full_score,
            }
            for q in parsed.questions
        ],
        warnings=list(parsed.warnings),
    )


@router.post("/parse-standard-answers", response_model=StandardAnswerParseResult)
async def parse_standard_answers_preview(
    file: UploadFile = File(...),
    _: User = Depends(require_teacher),
):
    """解析标准答案 docx（无需已有试卷），用于创建前预览填入表单。"""
    if not file.filename or not file.filename.lower().endswith(".docx"):
        raise HTTPException(400, "仅支持 .docx")
    tmp_path = await save_upload_to_temp(file)
    try:
        parsed = parse_answer_docx(tmp_path)
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
    return StandardAnswerParseResult(
        answers=[
            {"question_no": a.question_no, "answer_text": a.answer_text}
            for a in parsed.answers
        ],
        warnings=list(parsed.warnings),
    )


@router.post("/{paper_id}/standard-answers/upload", response_model=StandardAnswerUploadResult)
async def upload_standard_answers(
    paper_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    """上传标准答案 docx：正文格式与学生卷相同（【题号】+ 答案），文件名任意。"""
    get_paper_for_user(db, paper_id, user)
    if not file.filename or not file.filename.lower().endswith(".docx"):
        raise HTTPException(400, "仅支持 .docx")

    tmp_path = await save_upload_to_temp(file)
    try:
        updated, warnings = apply_standard_answers_from_docx(db, paper_id, tmp_path)
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass

    if not updated:
        raise HTTPException(400, "未能更新任何题目的标准答案，请检查题号与格式")

    return StandardAnswerUploadResult(updated=updated, warnings=warnings)
