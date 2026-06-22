import pytest

from app.nlp.exceptions import InvalidFilenameError
from app.nlp.filename_parser import parse_filename


def test_valid_filename():
    info = parse_filename("20210001_张三.docx")
    assert info.student_no == "20210001"
    assert info.student_name == "张三"


def test_invalid_no_underscore():
    with pytest.raises(InvalidFilenameError):
        parse_filename("张三.docx")


def test_invalid_extension():
    with pytest.raises(InvalidFilenameError):
        parse_filename("20210001_张三.pdf")
