from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.config import settings

router = APIRouter(prefix="/templates", tags=["模板"])


@router.get("/paper-spec")
def download_paper_spec_template():
    path = settings.templates_dir / "paper_spec_template.docx"
    if not path.exists():
        raise HTTPException(404, "模板不存在，请运行 python -m scripts.create_test_data")
    return FileResponse(
        path,
        filename="paper_spec_template.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


@router.get("/answer")
def download_answer_template():
    path = settings.templates_dir / "answer_template.docx"
    if not path.exists():
        raise HTTPException(404, "模板不存在，请运行 python -m scripts.create_samples")
    return FileResponse(
        path,
        filename="answer_template.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
