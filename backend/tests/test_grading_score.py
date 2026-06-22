from app.services.score_mapping import similarity_to_score


def test_similarity_to_score_segments():
    assert similarity_to_score(0.9, 10.0) == 10.0
    assert similarity_to_score(0.75, 10.0) == 8.5
    assert similarity_to_score(0.6, 10.0) == 6.5
    assert similarity_to_score(0.3, 10.0) == 4.5
