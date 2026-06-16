# Middleware: Rate Limiter

## Token Bucket Algorithm (Atomic Lua Script)

The rate limiter uses a token bucket algorithm backed by Redis, executed atomically via a Lua script.

### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `RATE_LIMIT_DEFAULT_CAPACITY` | 10 | Maximum burst size |
| `RATE_LIMIT_DEFAULT_REFILL` | 2 | Tokens added per second |

### Route-Specific Overrides

| Route | Capacity | Refill Rate |
|-------|----------|-------------|
| `/api/interviewer/submit` | 5 | 0.5/s |
| `/api/resume/review` | 3 | 0.2/s |
| `/docs` | — | Exempt |
| `/redoc` | — | Exempt |
| `/openapi.json` | — | Exempt |
| `/api/health` | — | Exempt |

### How It Works

1. **Client identification**: Uses `request.client.host` (client IP).
2. **Redis key**: `rate_limit:{client_ip}` stored as a hash with `tokens` and `last_refill` fields.
3. **On each request**:
   - Load Lua script via `SCRIPT LOAD` (cached SHA on subsequent calls)
   - Lua calculates elapsed time since last refill
   - Adds `elapsed * REFILL_RATE` tokens (capped at `CAPACITY`)
   - If tokens ≥ 1: consumes 1 token, allows request (`return {1, 0}`)
   - Otherwise: returns `HTTP 429` with `Retry-After` header (`return {0, retry_after}`)
4. **Atomicity**: All Redis operations run inside the Lua script — no race conditions.
5. **Fallback**: If Redis is unavailable, the request is allowed through (degraded mode with warning log).

### Lua Script

```lua
local data = redis.call('HMGET', key, 'tokens', 'last_refill')
local tokens = capacity
local last_refill = now
if data[1] then
    tokens = tonumber(data[1])
    last_refill = tonumber(data[2])
end
local elapsed = now - last_refill
tokens = math.min(capacity, tokens + elapsed * refill_rate)
if tokens >= 1 then
    tokens = tokens - 1
    redis.call('HMSET', key, 'tokens', tokens, 'last_refill', now)
    redis.call('EXPIRE', key, 60)
    return {1, 0}
else
    local retry_after = math.ceil((1 - tokens) / refill_rate)
    redis.call('EXPIRE', key, 60)
    return {0, retry_after}
end
```

## Registration

```python
from app.middleware.rate_limiter import TokenBucketMiddleware

app.add_middleware(TokenBucketMiddleware)
```
