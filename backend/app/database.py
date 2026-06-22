from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _sqlite_add_missing_columns() -> None:
    if not settings.database_url.startswith("sqlite"):
        return
    from sqlalchemy import inspect, text

    insp = inspect(engine)
    if "questions" not in insp.get_table_names():
        return
    cols = {c["name"] for c in insp.get_columns("questions")}
    if "reference_embedding" not in cols:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE questions ADD COLUMN reference_embedding TEXT"))
    if "exam_papers" in insp.get_table_names():
        paper_cols = {c["name"] for c in insp.get_columns("exam_papers")}
        if "total_score" not in paper_cols:
            with engine.begin() as conn:
                conn.execute(
                    text("ALTER TABLE exam_papers ADD COLUMN total_score FLOAT DEFAULT 100.0")
                )


def init_db() -> None:
    from app import models  # noqa: F401

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    (settings.upload_dir.parent / "data").mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    _sqlite_add_missing_columns()
