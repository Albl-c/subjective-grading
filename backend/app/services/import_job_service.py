import json
import shutil
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.models.import_job import FileParseStatus, ImportJob, ImportJobFile, ImportJobStatus
from app.models.paper import Question
from app.models.submission import BatchStatus, GradingResult, Submission, SubmissionBatch
from app.services.docx_import_service import parse_single_file


def _validate_upload_limits(files: list[UploadFile]) -> None:
    if len(files) > settings.max_files_per_job:
        raise ValueError(f"单次最多上传 {settings.max_files_per_job} 个文件")
    total = 0
    max_bytes = settings.max_file_size_mb * 1024 * 1024
    for f in files:
        if not f.filename or not f.filename.lower().endswith(".docx"):
            raise ValueError(f"仅支持 .docx: {f.filename}")
        total += f.size or 0
        if (f.size or 0) > max_bytes:
            raise ValueError(f"文件过大: {f.filename}")
    if total > settings.max_total_size_mb * 1024 * 1024:
        raise ValueError(f"总大小超过 {settings.max_total_size_mb}MB")


def create_import_job(
    db: Session,
    paper_id: int,
    uploader_id: int,
    files: list[UploadFile],
) -> ImportJob:
    _validate_upload_limits(files)

    job = ImportJob(
        paper_id=paper_id,
        uploader_id=uploader_id,
        status=ImportJobStatus.created,
        total_files=len(files),
    )
    db.add(job)
    db.flush()

    job_dir = settings.upload_dir / str(job.id)
    job_dir.mkdir(parents=True, exist_ok=True)

    for upload in files:
        filename = upload.filename or "unknown.docx"
        dest = job_dir / filename
        with dest.open("wb") as out:
            shutil.copyfileobj(upload.file, out)

        jf = ImportJobFile(
            job_id=job.id,
            original_filename=filename,
            stored_path=str(dest),
            parse_status=FileParseStatus.pending,
        )
        db.add(jf)

    db.commit()
    db.refresh(job)
    return job


def run_import_job_parsing(db: Session, job_id: int) -> None:
    job = db.query(ImportJob).filter(ImportJob.id == job_id).first()
    if not job:
        return

    job.status = ImportJobStatus.parsing
    db.commit()

    files = db.query(ImportJobFile).filter(ImportJobFile.job_id == job_id).all()
    success = 0
    failed = 0

    for jf in files:
        if jf.stored_path:
            parse_single_file(db, jf, Path(jf.stored_path), job.paper_id)
        db.refresh(jf)
        if jf.parse_status == FileParseStatus.parsed:
            success += 1
        else:
            failed += 1

    job.success_count = success
    job.failed_count = failed
    if success == 0:
        job.status = ImportJobStatus.failed
    elif failed > 0:
        job.status = ImportJobStatus.partial_failed
    else:
        job.status = ImportJobStatus.preview_ready
    db.commit()


def confirm_import_job(db: Session, job_id: int) -> int:
    """确认导入：成功解析的文件写入 submissions，同学号覆盖。"""
    job = db.query(ImportJob).filter(ImportJob.id == job_id).first()
    if not job or job.status not in (
        ImportJobStatus.preview_ready,
        ImportJobStatus.partial_failed,
    ):
        raise ValueError("任务状态不允许确认")

    imported = 0
    files = (
        db.query(ImportJobFile)
        .filter(
            ImportJobFile.job_id == job_id,
            ImportJobFile.parse_status == FileParseStatus.parsed,
        )
        .all()
    )

    for jf in files:
        if not jf.parsed_json or not jf.user_id:
            continue
        data = json.loads(jf.parsed_json)

        _delete_existing_submissions(db, job.paper_id, jf.user_id)

        batch = SubmissionBatch(
            job_file_id=jf.id,
            user_id=jf.user_id,
            paper_id=job.paper_id,
            status=BatchStatus.text_ready,
        )
        db.add(batch)
        db.flush()

        for item in data.get("items", []):
            if item.get("status") not in ("ok", "empty") or not item.get("question_id"):
                continue
            sub = Submission(
                batch_id=batch.id,
                question_id=item["question_id"],
                user_id=jf.user_id,
                answer_text=item.get("answer_text", ""),
                source_type="docx",
                status="text_ready" if item.get("answer_text") else "empty",
            )
            db.add(sub)

        imported += 1

    from datetime import datetime, timezone

    job.status = ImportJobStatus.confirmed
    job.confirmed_at = datetime.now(timezone.utc)
    db.commit()
    return imported


def _delete_existing_submissions(db: Session, paper_id: int, user_id: int) -> None:
    question_ids = [
        q.id for q in db.query(Question).filter(Question.paper_id == paper_id).all()
    ]
    if not question_ids:
        return
    old_batches = (
        db.query(SubmissionBatch)
        .filter(
            SubmissionBatch.paper_id == paper_id,
            SubmissionBatch.user_id == user_id,
        )
        .all()
    )
    for batch in old_batches:
        subs = db.query(Submission).filter(Submission.batch_id == batch.id).all()
        for sub in subs:
            db.query(GradingResult).filter(GradingResult.submission_id == sub.id).delete()
        db.query(Submission).filter(Submission.batch_id == batch.id).delete()
        db.delete(batch)
    db.flush()
