# Middleware: Rate Limiter

## Token Bucket Algorithm

The rate limiter uses a token bucket algorithm backed by Redis.

### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `CAPACITY` | 10 | Maximum burst size |
| `REFILL_RATE` | 2 | Tokens added per second |

### Route-Specific Overrides

| Route | Capacity | Refill Rate |
|-------|----------|-------------|
| `/api/interviewer/submit` | 5 | 0.5/s |
| `/api/health` | — | Exempt |

### How It Works

1. **Client identification**: Uses `X-User-Id` header if present, otherwise falls back to client IP.
2. **Redis key**: `rate_limit:{client_id}` stored as a hash with `tokens` and `last_refill` fields.
3. **On each request**:
   - Calculate elapsed time since last refill
   - Add `elapsed * REFILL_RATE` tokens (capped at `CAPACITY`)
   - If tokens ≥ 1: consume 1 token, allow request
   - Otherwise: return `HTTP 429` with `Retry-After` header
4. **Atomicity**: All Redis operations use `MULTI/EXEC` via pipeline.
5. **Fallback**: If Redis is down, the middleware returns `HTTP 503 Service Unavailable`.

## Registration

```python
from app.middleware.rate_limiter import TokenBucketMiddleware

app.add_middleware(TokenBucketMiddleware)
```
