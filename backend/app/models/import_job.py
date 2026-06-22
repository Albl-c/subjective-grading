import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ImportJobStatus(str, enum.Enum):
    created = "created"
    parsing = "parsing"
    preview_ready = "preview_ready"
    partial_failed = "partial_failed"
    confirmed = "confirmed"
    grading = "grading"
    completed = "completed"
    failed = "failed"


class FileParseStatus(str, enum.Enum):
    pending = "pending"
    parsing = "parsing"
    parsed = "parsed"
    parse_failed = "parse_failed"


class ImportJob(Base):
    __tablename__ = "import_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    paper_id: Mapped[int] = mapped_column(ForeignKey("exam_papers.id"), index=True)
    uploader_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    status: Mapped[ImportJobStatus] = mapped_column(
        Enum(ImportJobStatus), default=ImportJobStatus.created
    )
    total_files: Mapped[int] = mapped_column(Integer, default=0)
    success_count: Mapped[int] = mapped_column(Integer, default=0)
    failed_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime)

    paper: Mapped["ExamPaper"] = relationship(back_populates="import_jobs")
    files: Mapped[list["ImportJobFile"]] = relationship(back_populates="job", cascade="all, delete-orphan")


class ImportJobFile(Base):
    __tablename__ = "import_job_files"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("import_jobs.id"), index=True)
    original_filename: Mapped[str] = mapped_column(String(255))
    stored_path: Mapped[str | None] = mapped_column(String(512))
    student_no: Mapped[str | None] = mapped_column(String(32))
    student_name: Mapped[str | None] = mapped_column(String(64))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    parse_status: Mapped[FileParseStatus] = mapped_column(
        Enum(FileParseStatus), default=FileParseStatus.pending
    )
    error_code: Mapped[str | None] = mapped_column(String(64))
    error_message: Mapped[str | None] = mapped_column(Text)
    parsed_json: Mapped[str | None] = mapped_column(Text)

    job: Mapped["ImportJob"] = relationship(back_populates="files")
    submission_batch: Mapped["SubmissionBatch | None"] = relationship(
        back_populates="job_file", uselist=False
    )
