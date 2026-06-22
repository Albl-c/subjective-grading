class ParseError(Exception):
    """解析相关错误基类."""

    code: str = "PARSE_ERROR"

    def __init__(self, message: str, code: str | None = None):
        super().__init__(message)
        if code:
            self.code = code


class InvalidFilenameError(ParseError):
    code = "INVALID_FILENAME"


class DocxParseError(ParseError):
    code = "DOCX_PARSE_ERROR"
