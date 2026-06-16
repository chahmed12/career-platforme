import logging
from typing import List, Any
from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.rag.embedding import embed_texts
from app.core.config import get_settings

logger = logging.getLogger("career.search")


@dataclass
class SearchResult:
    content: str
    section_type: str
    chunk_index: int
    metadata: dict
    vector_score: float = 0.0
    keyword_score: float = 0.0
    combined_score: float = 0.0


def _keyword_search(query: str, documents: List[str]) -> List[float]:
    if not documents:
        return []

    min_len = min(len(d) for d in documents) if documents else 0
    if min_len == 0:
        return [0.0] * len(documents)

    try:
        vectorizer = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            max_features=5000,
            stop_words="english",
        )
        tfidf_matrix = vectorizer.fit_transform(documents)
        query_vec = vectorizer.transform([query])
        scores = cosine_similarity(query_vec, tfidf_matrix).flatten()
        return scores.tolist()
    except (ValueError, Exception) as e:
        logger.warning("Keyword search failed: %s", e)
        return [0.0] * len(documents)


def _rrf_scores(
    vector_scores: List[float],
    keyword_scores: List[float],
    alpha: float = 0.7,
    k: int = 60,
) -> List[float]:
    n = len(vector_scores)
    if n == 0:
        return []

    vec_ranks = _scores_to_ranks(vector_scores)
    kw_ranks = _scores_to_ranks(keyword_scores)

    combined = []
    for i in range(n):
        vec_rrf = 1.0 / (k + vec_ranks[i]) if vec_ranks[i] >= 0 else 0
        kw_rrf = 1.0 / (k + kw_ranks[i]) if kw_ranks[i] >= 0 else 0
        rrf = alpha * vec_rrf + (1 - alpha) * kw_rrf
        combined.append(rrf)

    return combined


def _scores_to_ranks(scores: List[float]) -> List[int]:
    indexed = [(i, s) for i, s in enumerate(scores)]
    indexed.sort(key=lambda x: -x[1])
    ranks = [0] * len(scores)
    for rank, (orig_idx, _) in enumerate(indexed):
        ranks[orig_idx] = rank
    return ranks


async def hybrid_search(
    query: str,
    chunks: List[Any],
    top_k: int = 8,
    alpha: float = 0.7,
) -> List[SearchResult]:
    if not chunks:
        return []

    texts = [c.content for c in chunks]

    vector_embeddings = await embed_texts(texts)
    query_embedding = await embed_texts([query])

    if not vector_embeddings or not query_embedding:
        return []

    query_vec = np.array(query_embedding[0], dtype=np.float32).reshape(1, -1)
    chunk_vecs = np.array(vector_embeddings, dtype=np.float32)

    q_norm = np.linalg.norm(query_vec)
    c_norms = np.linalg.norm(chunk_vecs, axis=1, keepdims=True)

    if q_norm > 0:
        c_norms_adj = np.where(c_norms > 0, c_norms, 1)
        vector_scores = (query_vec @ chunk_vecs.T / (q_norm * c_norms_adj.T)).flatten().tolist()
    else:
        vector_scores = [0.0] * len(chunks)

    keyword_scores = _keyword_search(query, texts)
    combined_scores = _rrf_scores(vector_scores, keyword_scores, alpha=alpha)

    results = []
    for i, chunk in enumerate(chunks):
        results.append(SearchResult(
            content=chunk.content,
            section_type=chunk.section_type or "unknown",
            chunk_index=chunk.chunk_index,
            metadata=chunk.metadata,
            vector_score=round(vector_scores[i], 4),
            keyword_score=round(keyword_scores[i], 4),
            combined_score=round(combined_scores[i], 4),
        ))

    results.sort(key=lambda r: -r.combined_score)

    return results[:top_k]
