import asyncio
from typing import List, Optional
from functools import lru_cache

import numpy as np
from chromadb.utils import embedding_functions

from app.core.config import get_settings
from app.core.redis_client import cache_key, cache_get, cache_set


ef: Optional[embedding_functions.DefaultEmbeddingFunction] = None


def _get_ef():
    global ef
    if ef is None:
        ef = embedding_functions.DefaultEmbeddingFunction()
    return ef


def _embed_sync(texts: List[str]) -> List[List[float]]:
    ef = _get_ef()
    result = ef(texts)
    if isinstance(result, np.ndarray):
        return [row.tolist() for row in result]
    return [row.tolist() if isinstance(row, np.ndarray) else row for row in result]


async def embed_texts(texts: List[str], use_cache: bool = True) -> List[List[float]]:
    if not texts:
        return []

    if use_cache and len(texts) == 1:
        key = cache_key("emb", texts[0][:200])
        cached = await cache_get(key)
        if cached:
            return [cached]

    embeddings = await asyncio.to_thread(_embed_sync, texts)

    if use_cache and len(texts) == 1 and embeddings:
        key = cache_key("emb", texts[0][:200])
        await cache_set(key, embeddings[0])

    return embeddings


async def embed_text(text: str) -> List[float]:
    result = await embed_texts([text])
    return result[0] if result else []


async def compute_similarity(text_a: str, text_b: str) -> float:
    emb_a = await embed_text(text_a)
    emb_b = await embed_text(text_b)

    vec_a = np.array(emb_a, dtype=np.float32)
    vec_b = np.array(emb_b, dtype=np.float32)

    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return float(np.dot(vec_a, vec_b) / (norm_a * norm_b))
