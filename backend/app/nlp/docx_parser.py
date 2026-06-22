import re
from dataclasses import dataclass, field
from pathlib import Path

from docx import Document

from app.config import settings
from app.nlp.exceptions import DocxParseError

METADATA_LINE = re.compile(r"^(学号|姓名)\s*[:：]")


@dataclass
class QuestionAnswer:
    question_no: str
    answer_text: str


@dataclass
class DocxParseResult:
    answers: list[QuestionAnswer] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _compile_patterns() -> list[re.Pattern[str]]:
    return [re.compile(p) for p in settings.question_header_patterns]


def _normalize_question_no(raw: str) -> str:
    return str(int(raw)) if raw.isdigit() else raw.lstrip("0") or raw


def _match_question_header(text: str, patterns: list[re.Pattern[str]]) -> str | None:
    stripped = text.strip()
    if not stripped:
        return None
    for pattern in patterns:
        m = pattern.match(stripped)
        if m:
            return _normalize_question_no(m.group(1))
    return None


def parse_answer_docx(path: str | Path) -> DocxParseResult:
    """解析 docx 正文：仅题号 + 答案，忽略学号/姓名行。"""
    file_path = Path(path)
    if not file_path.exists():
        raise DocxParseError(f"文件不存在: {file_path}")

    try:
        doc = Document(str(file_path))
    except Exception as exc:
        raise DocxParseError(f"无法读取 docx: {exc}") from exc

    patterns = _compile_patterns()
    result = DocxParseResult()
    current_no: str | None = None
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_no, current_lines
        if current_no is not None:
            text = "\n".join(current_lines).strip()
            result.answers.append(QuestionAnswer(question_no=current_no, answer_text=text))
        current_no = None
        current_lines = []

    for para in doc.paragraphs:
        text = para.text
        if not text.strip():
            if current_no is not None:
                current_lines.append("")
            continue

        if METADATA_LINE.match(text.strip()):
            result.warnings.append(f"忽略正文中的元数据行: {text.strip()[:40]}")
            continue

        qno = _match_question_header(text, patterns)
        if qno is not None:
            flush()
            current_no = qno
            continue

        if current_no is None:
            if text.strip():
                result.warnings.append(f"题号前的非空内容已跳过: {text.strip()[:40]}")
            continue

        current_lines.append(text.rstrip())

    flush()

    if not result.answers:
        result.warnings.append("未识别到任何题号与答案")

    return result
