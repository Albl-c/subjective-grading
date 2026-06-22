"""句向量编码（CPU，懒加载）."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import TYPE_CHECKING

import numpy as np

from app.config import settings

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer

_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(settings.embedding_model_name)
    return _model


def encode_text(text: str) -> list[float]:
    if not text or not text.strip():
        return []
    model = get_model()
    vec = model.encode(text.strip(), normalize_embeddings=True)
    return vec.tolist()


def embedding_from_json(raw: str | None) -> np.ndarray | None:
    if not raw:
        return None
    try:
        data = json.loads(raw)
        return np.array(data, dtype=np.float32)
    except (json.JSONDecodeError, TypeError, ValueError):
        return None


def embedding_to_json(vec: list[float]) -> str:
    return json.dumps(vec)


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    a = np.array(vec_a, dtype=np.float32)
    b = np.array(vec_b, dtype=np.float32)
    if a.size == 0 or b.size == 0:
        return 0.0
    return float(np.dot(a, b))
