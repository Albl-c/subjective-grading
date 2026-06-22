from pydantic import BaseModel, Field


class QuestionCreate(BaseModel):
    number: str
    stem: str
    full_score: float = 10.0
    reference_answer: str | None = None


class QuestionUpdate(BaseModel):
    stem: str | None = None
    full_score: float | None = None
    reference_answer: str | None = None


class QuestionOut(BaseModel):
    id: int
    paper_id: int
    number: str
    stem: str
    full_score: float
    reference_answer: str | None
    has_reference: bool = False

    model_config = {"from_attributes": True}


class PaperCreate(BaseModel):
    title: str
    description: str | None = None


class QuestionDraft(BaseModel):
    number: str
    stem: str
    reference_answer: str | None = None
    full_score: float | None = None


class PaperCreateReview(BaseModel):
    title: str
    total_score: float = 100.0
    description: str | None = None
    questions: list[QuestionDraft]


class PaperUpdateReview(BaseModel):
    title: str | None = None
    total_score: float | None = None
    questions: list[QuestionDraft] | None = None


class PaperOut(BaseModel):
    id: int
    title: str
    total_score: float = 100.0
    description: str | None
    questions: list[QuestionOut] = []
    paper_full_score: float = 0.0

    model_config = {"from_attributes": True}


class StandardAnswerUploadResult(BaseModel):
    updated: list[str]
    warnings: list[str] = []


class ParsedAnswerItem(BaseModel):
    question_no: str
    answer_text: str


class StandardAnswerParseResult(BaseModel):
    answers: list[ParsedAnswerItem]
    warnings: list[str] = []


class PaperSpecParseResult(BaseModel):
    total_score: float
    questions: list[QuestionDraft]
    warnings: list[str] = []
