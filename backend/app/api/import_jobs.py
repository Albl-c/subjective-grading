import json

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import require_teacher
from app.services.paper_access import get_import_job_for_user, get_paper_for_user
from app.database import SessionLocal, get_db
from app.models.import_job import FileParseStatus, ImportJob, ImportJobFile
from app.models.user import User
from app.schemas.import_job import (
    ImportJobCreated,
    ImportJobFileOut,
    ImportJobOut,
    ImportJobSummary,
)
from app.services.import_job_service import (
    confirm_import_job,
    create_import_job,
    run_import_job_parsing,
)

router = APIRouter(prefix="/import-jobs", tags=["批量导入"])


def _run_parsing_task(job_id: int) -> None:
    db = SessionLocal()
    try:
        run_import_job_parsing(db, job_id)
    finally:
        db.close()


def _job_to_out(job: ImportJob, db: Session) -> ImportJobOut:
    files = db.query(ImportJobFile).filter(ImportJobFile.job_id == job.id).all()
    file_outs = []
    for f in files:
        warnings: list[str] = []
        q_count = 0
        if f.parsed_json and f.parse_status == FileParseStatus.parsed:
            data = json.loads(f.parsed_json)
            warnings = data.get("warnings", [])
            q_count = sum(1 for i in data.get("items", []) if i.get("status") == "ok")
        file_outs.append(
            ImportJobFileOut(
                id=f.id,
                filename=f.original_filename,
                student_no=f.student_no,
                student_name=f.student_name,
                status=f.parse_status.value,
                error_code=f.error_code,
                error_message=f.error_message,
                questions_found=q_count,
                warnings=warnings,
            )
        )
    return ImportJobOut(
        import_job_id=job.id,
        status=job.status.value,
        summary=ImportJobSummary(
            total=job.total_files,
            success=job.success_count,
            failed=job.failed_count,
        ),
        files=file_outs,
    )


@router.post("", response_model=ImportJobCreated)
async def create_job(
    background_tasks: BackgroundTasks,
    paper_id: int = Form(...),
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    get_paper_for_user(db, paper_id, user)
    try:
        job = create_import_job(db, paper_id, user.id, files)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    background_tasks.add_task(_run_parsing_task, job.id)
    return ImportJobCreated(
        import_job_id=job.id,
        status=job.status.value,
        message="上传成功，正在后台解析",
    )


@router.get("/{job_id}", response_model=ImportJobOut)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    job = get_import_job_for_user(db, job_id, user)
    return _job_to_out(job, db)


@router.post("/{job_id}/confirm")
def confirm_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_teacher),
):
    get_import_job_for_user(db, job_id, user)
    try:
        count = confirm_import_job(db, job_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    return {"message": "确认导入成功", "imported_students": count}
