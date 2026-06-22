from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.database import SessionLocal
from app.models.paper import ExamPaper, Question
from app.models.user import User, UserRole


def seed_if_empty() -> None:
    db = SessionLocal()
    try:
        if db.query(User).first():
            return
        teacher = User(
            username="teacher",
            password_hash=hash_password("teacher123"),
            name="张老师",
            role=UserRole.teacher,
        )
        db.add(teacher)
        db.flush()

        students = [
            ("20210001", "张三", "student01"),
            ("20210002", "李四", "student02"),
            ("20210003", "王五", "student03"),
        ]
        for sno, name, username in students:
            db.add(
                User(
                    username=username,
                    password_hash=hash_password("student123"),
                    student_no=sno,
                    name=name,
                    role=UserRole.student,
                )
            )

        from app.services.score_utils import distribute_scores

        paper = ExamPaper(
            title="计算机网络期中简答",
            description="示例试卷",
            total_score=100.0,
            created_by=teacher.id,
        )
        db.add(paper)
        db.flush()

        qa = [
            ("1", "简述 TCP 三次握手的过程。", "SYN、SYN+ACK、ACK"),
            ("2", "什么是死锁？列举四个必要条件。", "互斥、占有且等待、不可抢占、循环等待"),
        ]
        scores = distribute_scores(100.0, len(qa))
        for (num, stem, ref), sc in zip(qa, scores):
            db.add(
                Question(
                    paper_id=paper.id,
                    number=num,
                    stem=stem,
                    full_score=sc,
                    reference_answer=ref,
                )
            )

        db.commit()
    finally:
        db.close()
