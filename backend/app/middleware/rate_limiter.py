import time
from typing import Optional

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.core.redis_client import redis_client

CAPACITY = 10
REFILL_RATE = 2

ROUTE_POLICIES = {
    "/api/interviewer/submit": {"capacity": 5, "refill_rate": 0.5},
    "/api/health": None,
}


class TokenBucketMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path in ROUTE_POLICIES and ROUTE_POLICIES[request.url.path] is None:
            return await call_next(request)

        policy = ROUTE_POLICIES.get(request.url.path, {})
        capacity = policy.get("capacity", CAPACITY) if policy else CAPACITY
        refill_rate = policy.get("refill_rate", REFILL_RATE) if policy else REFILL_RATE

        client_id = request.headers.get("X-User-Id") or request.client.host
        key = f"rate_limit:{client_id}"

        try:
            allowed, retry_after = await self.check_rate_limit(key, capacity, refill_rate)
            if not allowed:
                raise HTTPException(
                    status_code=429,
                    detail="Too many requests",
                    headers={"Retry-After": str(retry_after)},
                )
        except HTTPException:
            raise
        except Exception:
            return Response("Service Unavailable", status_code=503)

        return await call_next(request)

    async def check_rate_limit(self, key: str, capacity: int, refill_rate: float):
        now = time.time()
        pipe = redis_client.pipeline()
        pipe.hgetall(key)
        result = await pipe.execute()
        data = result[0]

        if not data:
            tokens = capacity - 1
            last_refill = now
            pipe = redis_client.pipeline()
            pipe.hset(key, mapping={"tokens": tokens, "last_refill": last_refill})
            pipe.expire(key, 60)
            await pipe.execute()
            return True, 0

        stored_tokens = float(data.get("tokens", capacity))
        last_refill = float(data.get("last_refill", now))

        elapsed = now - last_refill
        tokens_to_add = elapsed * refill_rate
        tokens = min(capacity, stored_tokens + tokens_to_add)

        if tokens >= 1:
            tokens -= 1
            pipe = redis_client.pipeline()
            pipe.hset(key, mapping={"tokens": tokens, "last_refill": now})
            pipe.expire(key, 60)
            await pipe.execute()
            return True, 0

        retry_after = (1 - tokens) / refill_rate
        return False, round(retry_after, 2)
