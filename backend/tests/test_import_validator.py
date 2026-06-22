from app.nlp.docx_parser import QuestionAnswer
from app.nlp.import_validator import validate_answers


def test_unknown_and_missing():
    answers = [QuestionAnswer("1", "答案一"), QuestionAnswer("99", "未知题")]
    qmap = {"1": 101, "2": 102}
    result = validate_answers(answers, qmap, {"1", "2"})
    statuses = {i.question_no: i.status for i in result.items}
    assert statuses["1"] == "ok"
    assert statuses["99"] == "unknown_question"
    assert statuses["2"] == "missing_required"
