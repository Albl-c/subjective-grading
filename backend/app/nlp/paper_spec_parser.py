"""解析教师试卷规格 docx：总分、题号、题干、满分、标准答案。"""

import re
from dataclasses import dataclass, field
from pathlib import Path

from docx import Document

from app.config import settings
from app.nlp.docx_parser import _compile_patterns, _match_question_header, _normalize_question_no
from app.nlp.exceptions import DocxParseError
from app.services.score_utils import distribute_scores

TOTAL_SCORE_LINE = re.compile(r"^(?:试卷)?总分\s*[:：]\s*([\d.]+)\s*$", re.IGNORECASE)
FULL_SCORE_LINE = re.compile(r"^满分\s*[:：]\s*([\d.]+)\s*$", re.IGNORECASE)
COMBINED_Q_HEADER = re.compile(
    r"^【\s*(\d+)\s*】\s*满分\s*[:：]\s*([\d.]+)\s*$",
    re.IGNORECASE,
)
STEM_LINE = re.compile(r"^(?:题目|题干)\s*[:：]\s*(.*)$", re.IGNORECASE)
ANSWER_LINE = re.compile(r"^(?:标准答案|参考答案)\s*[:：]\s*(.*)$", re.IGNORECASE)


@dataclass
class ParsedQuestion:
    number: str
    stem: str
    full_score: float | None
    reference_answer: str


@dataclass
class PaperSpecParseResult:
    total_score: float = 100.0
    questions: list[ParsedQuestion] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class _Block:
    number: str
    full_score: float | None = None
    stem_lines: list[str] = field(default_factory=list)
    answer_lines: list[str] = field(default_factory=list)
    field: str | None = None  # stem | answer


def _parse_total_score(text: str) -> float | None:
    m = TOTAL_SCORE_LINE.match(text.strip())
    if m:
        return float(m.group(1))
    return None


def _parse_full_score(text: str) -> float | None:
    m = FULL_SCORE_LINE.match(text.strip())
    if m:
        return float(m.group(1))
    return None


def _flush_block(block: _Block | None, warnings: list[str]) -> ParsedQuestion | None:
    if block is None:
        return None
    stem = "\n".join(block.stem_lines).strip()
    answer = "\n".join(block.answer_lines).strip()
    if not stem:
        warnings.append(f"题号 {block.number} 缺少题干")
        return None
    if not answer:
        warnings.append(f"题号 {block.number} 缺少标准答案")
        return None
    return ParsedQuestion(
        number=block.number,
        stem=stem,
        full_score=block.full_score,
        reference_answer=answer,
    )


def parse_paper_spec_docx(path: str | Path) -> PaperSpecParseResult:
    file_path = Path(path)
    if not file_path.exists():
        raise DocxParseError(f"文件不存在: {file_path}")

    try:
        doc = Document(str(file_path))
    except Exception as exc:
        raise DocxParseError(f"无法读取 docx: {exc}") from exc

    patterns = _compile_patterns()
    result = PaperSpecParseResult()
    block: _Block | None = None
    parsed_total: float | None = None

    def flush_question() -> None:
        nonlocal block
        q = _flush_block(block, result.warnings)
        if q:
            result.questions.append(q)
        block = None

    for para in doc.paragraphs:
        text = para.text
        stripped = text.strip()
        if not stripped:
            if block and block.field:
                if block.field == "stem":
                    block.stem_lines.append("")
                elif block.field == "answer":
                    block.answer_lines.append("")
            continue

        if block is None:
            ts = _parse_total_score(stripped)
            if ts is not None:
                parsed_total = ts
                continue

        combined = COMBINED_Q_HEADER.match(stripped)
        if combined:
            flush_question()
            block = _Block(number=_normalize_question_no(combined.group(1)))
            block.full_score = float(combined.group(2))
            continue

        qno = _match_question_header(stripped, patterns)
        if qno is not None:
            flush_question()
            block = _Block(number=qno)
            continue

        if block is None:
            if not TOTAL_SCORE_LINE.match(stripped):
                result.warnings.append(f"题号前的非空内容已跳过: {stripped[:40]}")
            continue

        fs = _parse_full_score(stripped)
        if fs is not None:
            block.full_score = fs
            block.field = None
            continue

        stem_m = STEM_LINE.match(stripped)
        if stem_m:
            block.field = "stem"
            if stem_m.group(1).strip():
                block.stem_lines.append(stem_m.group(1).strip())
            continue

        ans_m = ANSWER_LINE.match(stripped)
        if ans_m:
            block.field = "answer"
            if ans_m.group(1).strip():
                block.answer_lines.append(ans_m.group(1).strip())
            continue

        if block.field == "stem":
            block.stem_lines.append(text.rstrip())
        elif block.field == "answer":
            block.answer_lines.append(text.rstrip())
        else:
            result.warnings.append(f"题号 {block.number} 未识别行已跳过: {stripped[:40]}")

    flush_question()

    if not result.questions:
        raise DocxParseError("未识别到有效题目，请检查 Word 格式（题号、题干、标准答案）")

    result.total_score = parsed_total if parsed_total is not None else 100.0

    # 缺省每题满分：按总分均分
    need_scores = [q for q in result.questions if q.full_score is None]
    if need_scores:
        distributed = distribute_scores(result.total_score, len(result.questions))
        for i, q in enumerate(result.questions):
            if q.full_score is None:
                q.full_score = distributed[i]

    sum_scores = round(sum(float(q.full_score or 0) for q in result.questions), 2)
    if parsed_total is not None and abs(sum_scores - parsed_total) > 0.01:
        result.warnings.append(
            f"各题满分之和（{sum_scores}）与文首试卷总分（{parsed_total}）不一致，保存时将按各题之和为准"
        )
    result.total_score = sum_scores

    return result
