from app.config import settings


def similarity_to_score(similarity: float, full_score: float) -> float:
    """按配置分段将相似度映射为得分。"""
    ratio = 0.45
    for threshold, score_ratio in sorted(settings.score_segments, reverse=True):
        if similarity >= threshold:
            ratio = score_ratio
            break
    return round(full_score * ratio, 2)
