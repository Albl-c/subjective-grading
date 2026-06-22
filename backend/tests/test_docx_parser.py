from pathlib import Path

import pytest

from app.nlp.docx_parser import parse_answer_docx

SAMPLES = Path(__file__).resolve().parents[2] / "samples"


def test_parse_normal():
    result = parse_answer_docx(SAMPLES / "20210001_张三.docx")
    assert len(result.answers) == 2
    assert result.answers[0].question_no == "1"
    assert "SYN" in result.answers[0].answer_text
    assert result.answers[1].question_no == "2"
    assert "死锁" in result.answers[1].answer_text


def test_parse_missing_question():
    result = parse_answer_docx(SAMPLES / "20210002_李四_缺第2题.docx")
    assert len(result.answers) == 1
    assert result.answers[0].question_no == "1"
