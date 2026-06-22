"""教师试卷访问控制：每位教师仅可操作自己创建的试卷。"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.import_job import ImportJob
from app.models.paper import ExamPaper
from app.models.user import User, UserRole


def _is_admin(user: User) -> bool:
    return user.role == UserRole.admin


def list_papers_for_user(db: Session, user: User) -> list[ExamPaper]:
    q = db.query(ExamPaper).order_by(ExamPaper.id.desc())
    if not _is_admin(user):
        q = q.filter(ExamPaper.created_by == user.id)
    return q.all()


def get_paper_for_user(db: Session, paper_id: int, user: User) -> ExamPaper:
    paper = db.query(ExamPaper).filter(ExamPaper.id == paper_id).first()
    if not paper:
        raise HTTPException(404, "试卷不存在")
    if not _is_admin(user) and paper.created_by != user.id:
        raise HTTPException(404, "试卷不存在")
    return paper


def get_import_job_for_user(db: Session, job_id: int, user: User) -> ImportJob:
    job = db.query(ImportJob).filter(ImportJob.id == job_id).first()
    if not job:
        raise HTTPException(404, "导入任务不存在")
    get_paper_for_user(db, job.paper_id, user)
    if not _is_admin(user) and job.uploader_id != user.id:
        raise HTTPException(403, "无权访问该导入任务")
    return job
