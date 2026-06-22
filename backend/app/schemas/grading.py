from pydantic import BaseModel


class GradePaperResponse(BaseModel):
    paper_id: int
    graded_count: int
    message: str = "评阅完成"


class SubmissionGradeItem(BaseModel):
    submission_id: int | None = None
    question_no: str
    question_stem: str
    answer_preview: str
    score: float
    full_score: float
    similarity: float | None = None
    feedback: str | None = None
    status: str
    graded: bool = False


class StudentPaperResult(BaseModel):
    user_id: int
    student_no: str | None
    student_name: str
    batch_id: int
    earned_score: float
    paper_full_score: float
    is_graded: bool
    items: list[SubmissionGradeItem]


class PaperResultsOut(BaseModel):
    paper_id: int
    paper_full_score: float
    has_any_grading: bool
    grading_basis: str
    students: list[StudentPaperResult]
