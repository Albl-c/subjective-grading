from pathlib import Path

import pytest
from docx import Document

from app.nlp.exceptions import DocxParseError
from app.nlp.paper_spec_parser import parse_paper_spec_docx

FIXTURES = Path(__file__).parent / "fixtures" / "paper_spec"


def _write(path: Path, paragraphs: list[str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    for p in paragraphs:
        doc.add_paragraph(p)
    doc.save(str(path))
    return path


def test_parse_valid_two_questions(tmp_path):
    path = _write(
        tmp_path / "valid.docx",
        [
            "试卷总分：100",
            "",
            "【1】满分：50",
            "题目：",
            "简述 TCP 三次握手的过程。",
            "标准答案：",
            "客户端发 SYN；服务器 SYN+ACK；客户端 ACK。",
            "",
            "【2】满分：50",
            "题目：",
            "什么是死锁？",
            "标准答案：",
            "互斥、占有且等待、不可抢占、循环等待。",
        ],
    )
    result = parse_paper_spec_docx(path)
    assert result.total_score == 100.0
    assert len(result.questions) == 2
    assert result.questions[0].number == "1"
    assert "TCP" in result.questions[0].stem
    assert result.questions[0].full_score == 50.0
    assert "SYN" in result.questions[0].reference_answer


def test_parse_without_per_question_score(tmp_path):
    path = _write(
        tmp_path / "no_q_score.docx",
        [
            "总分：100",
            "",
            "【1】",
            "题目：",
            "第一题题干",
            "标准答案：",
            "第一题答案",
            "",
            "【2】",
            "题目：",
            "第二题题干",
            "参考答案：",
            "第二题答案",
        ],
    )
    result = parse_paper_spec_docx(path)
    assert result.total_score == 100.0
    assert result.questions[0].full_score == 50.0
    assert result.questions[1].full_score == 50.0


def test_parse_missing_answer_raises(tmp_path):
    path = _write(
        tmp_path / "no_answer.docx",
        [
            "【1】",
            "题目：",
            "只有题干",
        ],
    )
    with pytest.raises(DocxParseError):
        parse_paper_spec_docx(path)


def test_parse_score_mismatch_warning(tmp_path):
    path = _write(
        tmp_path / "mismatch.docx",
        [
            "试卷总分：100",
            "",
            "【1】满分：40",
            "题目：",
            "题一",
            "标准答案：",
            "答一",
            "",
            "【2】满分：40",
            "题目：",
            "题二",
            "标准答案：",
            "答二",
        ],
    )
    result = parse_paper_spec_docx(path)
    assert result.total_score == 80.0
    assert any("不一致" in w for w in result.warnings)
