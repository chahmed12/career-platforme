import json
import hashlib
from typing import Optional, Any

import redis.asyncio as aioredis

from app.core.config import get_settings


class RedisClient:
    def __init__(self):
        self._client: Optional[aioredis.Redis] = None

    async def get_client(self) -> aioredis.Redis:
        if self._client is None:
            self._client = aioredis.from_url(
                get_settings().REDIS_URL,
                decode_responses=True,
                socket_connect_timeout=3,
                socket_timeout=3,
            )
        return self._client

    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None


redis_client = RedisClient()


async def get_redis() -> aioredis.Redis:
    return await redis_client.get_client()


def cache_key(prefix: str, *parts: str) -> str:
    raw = ":".join(parts)
    h = hashlib.sha256(raw.encode()).hexdigest()[:16]
    return f"{get_settings().CACHE_PREFIX}{prefix}:{h}"


async def cache_get(key: str) -> Optional[Any]:
    r = await get_redis()
    data = await r.get(key)
    if data:
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return None
    return None


async def cache_set(key: str, value: Any, ttl: Optional[int] = None):
    r = await get_redis()
    ttl = ttl or get_settings().CACHE_TTL_SECONDS
    await r.setex(key, ttl, json.dumps(value))


async def cache_invalidate(pattern: str):
    r = await get_redis()
    cursor = 0
    keys = []
    while True:
        cursor, batch = await r.scan(cursor=cursor, match=pattern, count=100)
        keys.extend(batch)
        if cursor == 0:
            break
    if keys:
        await r.delete(*keys)
