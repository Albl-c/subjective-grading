from dataclasses import dataclass, field

from app.nlp.docx_parser import QuestionAnswer


@dataclass
class ValidatedAnswer:
    question_no: str
    answer_text: str
    status: str  # ok | empty | unknown_question | missing_required
    question_id: int | None = None


@dataclass
class ValidationResult:
    items: list[ValidatedAnswer] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok_count(self) -> int:
        return sum(1 for i in self.items if i.status == "ok")


def validate_answers(
    answers: list[QuestionAnswer],
    question_map: dict[str, int],
    required_numbers: set[str] | None = None,
) -> ValidationResult:
    """
    question_map: 题号字符串 -> question.id
    required_numbers: 试卷要求的题号集合；缺失则记 missing_required
    """
    result = ValidationResult()
    required = required_numbers or set(question_map.keys())
    seen: dict[str, int] = {}

    for ans in answers:
        if ans.question_no in seen:
            result.warnings.append(f"题号 {ans.question_no} 重复，以最后一次为准")
        seen[ans.question_no] = seen.get(ans.question_no, 0) + 1

        text = ans.answer_text.strip()
        if not text:
            result.items.append(
                ValidatedAnswer(
                    question_no=ans.question_no,
                    answer_text="",
                    status="empty",
                    question_id=question_map.get(ans.question_no),
                )
            )
            continue

        if ans.question_no not in question_map:
            result.items.append(
                ValidatedAnswer(
                    question_no=ans.question_no,
                    answer_text=text,
                    status="unknown_question",
                )
            )
            result.warnings.append(f"未知题号: {ans.question_no}")
            continue

        result.items.append(
            ValidatedAnswer(
                question_no=ans.question_no,
                answer_text=text,
                status="ok",
                question_id=question_map[ans.question_no],
            )
        )

    for num in required:
        if num not in seen:
            qid = question_map.get(num)
            result.items.append(
                ValidatedAnswer(
                    question_no=num,
                    answer_text="",
                    status="missing_required",
                    question_id=qid,
                )
            )
            result.warnings.append(f"缺少题号: {num}")

    result.items.sort(key=lambda x: (x.status != "ok", x.question_no))
    return result
