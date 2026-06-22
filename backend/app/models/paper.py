from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ExamPaper(Base):
    __tablename__ = "exam_papers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200))
    total_score: Mapped[float] = mapped_column(Float, default=100.0)
    description: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    questions: Mapped[list["Question"]] = relationship(back_populates="paper", cascade="all, delete-orphan")
    import_jobs: Mapped[list["ImportJob"]] = relationship(back_populates="paper")


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    paper_id: Mapped[int] = mapped_column(ForeignKey("exam_papers.id"), index=True)
    number: Mapped[str] = mapped_column(String(16), index=True)
    stem: Mapped[str] = mapped_column(Text)
    full_score: Mapped[float] = mapped_column(default=10.0)
    reference_answer: Mapped[str | None] = mapped_column(Text)
    reference_embedding: Mapped[str | None] = mapped_column(Text)

    paper: Mapped["ExamPaper"] = relationship(back_populates="questions")
    submissions: Mapped[list["Submission"]] = relationship(back_populates="question")
