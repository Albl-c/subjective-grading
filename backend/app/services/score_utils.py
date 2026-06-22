"""试卷满分均分到各题。"""


def distribute_scores(total_score: float, question_count: int) -> list[float]:
    if question_count <= 0:
        return []
    if question_count == 1:
        return [round(total_score, 2)]

    base = round(total_score / question_count, 2)
    scores = [base] * question_count
    remainder = round(total_score - sum(scores), 2)
    scores[-1] = round(scores[-1] + remainder, 2)
    return scores
