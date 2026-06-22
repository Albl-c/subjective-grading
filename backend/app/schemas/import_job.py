from pydantic import BaseModel


class ParsedQuestionPreview(BaseModel):
    question_no: str
    status: str
    preview: str = ""
    question_id: int | None = None


class ImportJobFileOut(BaseModel):
    id: int
    filename: str
    student_no: str | None
    student_name: str | None
    status: str
    error_code: str | None = None
    error_message: str | None = None
    questions_found: int = 0
    warnings: list[str] = []


class ImportJobSummary(BaseModel):
    total: int
    success: int
    failed: int


class ImportJobOut(BaseModel):
    import_job_id: int
    status: str
    summary: ImportJobSummary
    files: list[ImportJobFileOut]

    model_config = {"from_attributes": True}


class ImportJobCreated(BaseModel):
    import_job_id: int
    status: str
    message: str
