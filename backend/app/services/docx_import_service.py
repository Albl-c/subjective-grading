import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.import_job import FileParseStatus, ImportJobFile
from app.models.paper import Question
from app.models.user import User
from app.nlp.docx_parser import parse_answer_docx
from app.nlp.exceptions import InvalidFilenameError, ParseError
from app.nlp.filename_parser import parse_filename
from app.nlp.import_validator import validate_answers


def parse_single_file(
    db: Session,
    job_file: ImportJobFile,
    stored_path: Path,
    paper_id: int,
) -> None:
    """解析单个已保存的 docx，结果写入 job_file.parsed_json。"""
    job_file.parse_status = FileParseStatus.parsing
    db.commit()

    try:
        info = parse_filename(job_file.original_filename)
        job_file.student_no = info.student_no
        job_file.student_name = info.student_name

        user = db.query(User).filter(User.student_no == info.student_no).first()
        if not user:
            job_file.parse_status = FileParseStatus.parse_failed
            job_file.error_code = "STUDENT_NOT_FOUND"
            job_file.error_message = f"学号 {info.student_no} 不在系统中"
            db.commit()
            return

        job_file.user_id = user.id

        docx_result = parse_answer_docx(stored_path)
        questions = db.query(Question).filter(Question.paper_id == paper_id).all()
        question_map = {q.number: q.id for q in questions}
        required = set(question_map.keys())

        validation = validate_answers(docx_result.answers, question_map, required)

        payload = {
            "student_no": info.student_no,
            "student_name": info.student_name,
            "user_id": user.id,
            "warnings": docx_result.warnings + validation.warnings,
            "items": [
                {
                    "question_no": item.question_no,
                    "status": item.status,
                    "question_id": item.question_id,
                    "preview": (item.answer_text[:120] + "…")
                    if len(item.answer_text) > 120
                    else item.answer_text,
                    "answer_text": item.answer_text,
                }
                for item in validation.items
            ],
        }
        job_file.parsed_json = json.dumps(payload, ensure_ascii=False)
        job_file.parse_status = FileParseStatus.parsed
        job_file.error_code = None
        job_file.error_message = None
        db.commit()

    except InvalidFilenameError as exc:
        job_file.parse_status = FileParseStatus.parse_failed
        job_file.error_code = exc.code
        job_file.error_message = str(exc)
        db.commit()
    except ParseError as exc:
        job_file.parse_status = FileParseStatus.parse_failed
        job_file.error_code = getattr(exc, "code", "PARSE_ERROR")
        job_file.error_message = str(exc)
        db.commit()
    except Exception as exc:
        job_file.parse_status = FileParseStatus.parse_failed
        job_file.error_code = "INTERNAL_ERROR"
        job_file.error_message = str(exc)
        db.commit()
