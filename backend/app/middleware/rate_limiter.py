import logging
import time

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.redis_client import get_redis
from app.core.config import get_settings

logger = logging.getLogger("career.middleware.rate_limiter")

CAPACITY = get_settings().RATE_LIMIT_DEFAULT_CAPACITY
REFILL_RATE = get_settings().RATE_LIMIT_DEFAULT_REFILL

ROUTE_POLICIES = {
    "/docs": None,
    "/redoc": None,
    "/openapi.json": None,
    "/api/health": None,
    "/api/interviewer/submit": {"capacity": 5, "refill_rate": 0.5},
    "/api/resume/review": {"capacity": 3, "refill_rate": 0.2},
}

TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local capacity = tonumber(ARGV[1])
local refill_rate = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local data = redis.call('HMGET', key, 'tokens', 'last_refill')
local tokens = capacity
local last_refill = now

if data[1] then
    tokens = tonumber(data[1])
    last_refill = tonumber(data[2])
end

local elapsed = now - last_refill
local tokens_to_add = elapsed * refill_rate
tokens = math.min(capacity, tokens + tokens_to_add)

if tokens >= 1 then
    tokens = tokens - 1
    redis.call('HSET', key, 'tokens', tokens, 'last_refill', now)
    redis.call('EXPIRE', key, 60)
    return {1, 0}
else
    local retry_after = math.ceil((1 - tokens) / refill_rate)
    redis.call('EXPIRE', key, 60)
    return {0, retry_after}
end
"""


class TokenBucketMiddleware(BaseHTTPMiddleware):
    _script_sha: str | None = None

    async def dispatch(self, request: Request, call_next):
        if request.url.path in ROUTE_POLICIES and ROUTE_POLICIES[request.url.path] is None:
            return await call_next(request)

        policy = ROUTE_POLICIES.get(request.url.path, {})
        capacity = policy.get("capacity", CAPACITY) if policy else CAPACITY
        refill_rate = policy.get("refill_rate", REFILL_RATE) if policy else REFILL_RATE

        client_id = request.client.host
        key = f"rate_limit:{client_id}"

        try:
            redis = await get_redis()
            allowed, retry_after = await self._check_rate_limit_atomic(
                redis, key, capacity, refill_rate
            )
            if not allowed:
                raise HTTPException(
                    status_code=429,
                    detail="Too many requests",
                    headers={"Retry-After": str(retry_after)},
                )
        except HTTPException:
            raise
        except Exception as exc:
            logger.warning("Rate limiter error (allowing request): %s", exc)

        return await call_next(request)

    async def _check_rate_limit_atomic(
        self, redis, key: str, capacity: int, refill_rate: float
    ):
        now = int(time.time())
        if self._script_sha is None:
            self._script_sha = await redis.script_load(TOKEN_BUCKET_LUA)
        try:
            result = await redis.evalsha(self._script_sha, 1, key, str(capacity), str(refill_rate), str(now))
        except Exception:
            result = await redis.eval(TOKEN_BUCKET_LUA, 1, key, str(capacity), str(refill_rate), str(now))

        allowed = result[0] == 1
        retry_after = int(result[1]) if not allowed else 0
        return allowed, retry_after
