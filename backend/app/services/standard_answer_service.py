from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.models.paper import Question
from app.nlp.docx_parser import parse_answer_docx
from app.services.embedding_service import ensure_question_embedding
import tempfile
from pathlib import Path


def apply_standard_answers_from_docx(
    db: Session, paper_id: int, file_path: Path
) -> tuple[list[str], list[str]]:
    """从 docx 解析题号+答案，写入各题 reference_answer。"""
    parsed = parse_answer_docx(file_path)
    questions = {
        q.number: q for q in db.query(Question).filter(Question.paper_id == paper_id).all()
    }
    updated: list[str] = []
    warnings = list(parsed.warnings)

    for item in parsed.answers:
        q = questions.get(item.question_no)
        if not q:
            warnings.append(f"题号 {item.question_no} 不在本试卷中，已跳过")
            continue
        text = item.answer_text.strip()
        if not text:
            warnings.append(f"题号 {item.question_no} 答案为空，已跳过")
            continue
        q.reference_answer = text
        q.reference_embedding = None
        updated.append(item.question_no)

    db.commit()
    for num in updated:
        q = questions.get(num)
        if q:
            db.refresh(q)
            ensure_question_embedding(db, q)

    return updated, warnings


async def save_upload_to_temp(upload: UploadFile) -> Path:
    suffix = ".docx" if upload.filename and upload.filename.endswith(".docx") else ".docx"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    content = await upload.read()
    tmp.write(content)
    tmp.close()
    return Path(tmp.name)
