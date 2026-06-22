import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class BatchStatus(str, enum.Enum):
    text_ready = "text_ready"
    grading = "grading"
    graded = "graded"
    parse_failed = "parse_failed"


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("submission_batches.id"), index=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    answer_text: Mapped[str] = mapped_column(Text)
    source_type: Mapped[str] = mapped_column(String(16), default="docx")
    status: Mapped[str] = mapped_column(String(32), default="text_ready")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    batch: Mapped["SubmissionBatch"] = relationship(back_populates="submissions")
    question: Mapped["Question"] = relationship(back_populates="submissions")
    grading_result: Mapped["GradingResult | None"] = relationship(
        back_populates="submission", uselist=False
    )


class SubmissionBatch(Base):
    __tablename__ = "submission_batches"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    job_file_id: Mapped[int | None] = mapped_column(ForeignKey("import_job_files.id"), unique=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    paper_id: Mapped[int] = mapped_column(ForeignKey("exam_papers.id"), index=True)
    status: Mapped[BatchStatus] = mapped_column(Enum(BatchStatus), default=BatchStatus.text_ready)

    user: Mapped["User"] = relationship(back_populates="submission_batches")
    job_file: Mapped["ImportJobFile | None"] = relationship(back_populates="submission_batch")
    submissions: Mapped[list["Submission"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )


class GradingResult(Base):
    __tablename__ = "grading_results"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey("submissions.id"), unique=True)
    score: Mapped[float] = mapped_column(Float, default=0.0)
    overall_similarity: Mapped[float | None] = mapped_column(Float)
    detail_json: Mapped[str | None] = mapped_column(Text)
    feedback: Mapped[str | None] = mapped_column(Text)
    graded_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    submission: Mapped["Submission"] = relationship(back_populates="grading_result")
