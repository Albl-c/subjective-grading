import re
from dataclasses import dataclass

from app.nlp.exceptions import InvalidFilenameError

FILENAME_PATTERN = re.compile(r"^([^_]+)_(.+)\.docx$", re.IGNORECASE)


@dataclass(frozen=True)
class FilenameInfo:
    student_no: str
    student_name: str
    original_filename: str


def parse_filename(filename: str) -> FilenameInfo:
    """从上传文件名解析学号与姓名。身份唯一来源。"""
    name = filename.strip().replace("\\", "/").split("/")[-1]
    match = FILENAME_PATTERN.match(name)
    if not match:
        raise InvalidFilenameError(
            f"文件名不符合「学号_姓名.docx」格式: {name}",
            code="INVALID_FILENAME",
        )
    student_no = match.group(1).strip()
    student_name = match.group(2).strip()
    if not student_no or not student_name:
        raise InvalidFilenameError("学号或姓名为空", code="INVALID_FILENAME")
    return FilenameInfo(
        student_no=student_no,
        student_name=student_name,
        original_filename=name,
    )
