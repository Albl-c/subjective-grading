from sqlalchemy.orm import Session

from app.models.paper import Question
from app.nlp.encoder import embedding_to_json, encode_text


def ensure_question_embedding(db: Session, question: Question) -> bool:
    """若参考答案存在且未缓存向量，则计算并保存。"""
    ref = (question.reference_answer or "").strip()
    if not ref:
        return False
    if question.reference_embedding:
        return True
    vec = encode_text(ref)
    question.reference_embedding = embedding_to_json(vec)
    db.commit()
    return True


def ensure_paper_embeddings(db: Session, paper_id: int) -> int:
    questions = db.query(Question).filter(Question.paper_id == paper_id).all()
    count = 0
    for q in questions:
        if ensure_question_embedding(db, q):
            count += 1
    return count
