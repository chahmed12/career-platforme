import hashlib
import json
from typing import Optional, Any, Dict
from dataclasses import dataclass

from app.core.redis_client import get_redis
from app.core.config import get_settings


CACHE_PREFIX = get_settings().CACHE_PREFIX


def _make_key(*parts: str) -> str:
    raw = ":".join(parts)
    h = hashlib.sha256(raw.encode()).hexdigest()[:16]
    return f"{CACHE_PREFIX}llm:{h}"


@dataclass
class CachedResponse:
    response: Dict[str, Any]
    hit: bool = False


async def get_llm_cache(session_id: str, query_type: str, text_hash: str) -> Optional[CachedResponse]:
    r = await get_redis()
    key = _make_key(query_type, text_hash)
    data = await r.get(key)
    if data:
        try:
            return CachedResponse(response=json.loads(data), hit=True)
        except (json.JSONDecodeError, TypeError):
            pass
    return None


async def set_llm_cache(session_id: str, query_type: str, text_hash: str, response: Dict[str, Any]):
    r = await get_redis()
    key = _make_key(query_type, text_hash)
    ttl = get_settings().CACHE_TTL_SECONDS
    await r.setex(key, ttl, json.dumps(response))


def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]
