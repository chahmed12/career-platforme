# Infrastructure & Deployment

## Docker Compose

The application runs in 4 containers with health checks and logging:

```yaml
services:
  postgres:    # pgvector/pg:16 (port 5432)
  redis:       # Redis 7-alpine (port 6379, 512 MB maxmemory, allkeys-lru)
  backend:     # FastAPI (port 8000, hot-reload enabled)
  frontend:    # Static via serve (port 3000)
```

### Volumes
- `postgres_data` — Persistent PostgreSQL storage
- `redis_data` — Persistent Redis storage

### Health Checks
- `postgres`: `pg_isready -U user -d careerdb`
- `redis`: `redis-cli ping`
- `backend`: Dockerfile `HEALTHCHECK` (no explicit compose check; depends_on condition)

### Logging
- All services: `json-file` driver, 10 MB max per file, 3 rotated files

## Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DATABASE_URL` | PostgreSQL async connection string | `postgresql+asyncpg://user:password@postgres:5432/careerdb` | Yes |
| `REDIS_URL` | Redis connection string | `redis://redis:6379/0` | Yes |
| `GROQ_API_KEY` | Groq API key for LLM access | — | Yes |
| `GITHUB_TOKEN` | GitHub personal access token | — | Yes |
| `SECRET_KEY` | Application secret key | `dev-key-change-in-production` | Yes |
| `EMBEDDING_MODEL` | ONNX embedding model | `all-MiniLM-L6-v2` | No |
| `LLM_MODEL` | Groq model name | `llama-3.1-8b-instant` | No |
| `CACHE_TTL_SECONDS` | LLM / embedding cache TTL | `3600` | No |
| `RATE_LIMIT_DEFAULT_CAPACITY` | Default burst capacity | `10` | No |

## Backend Dockerfile

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --default-timeout=300 --no-cache-dir -r requirements.txt
RUN python -m spacy download en_core_web_lg
COPY . .
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
```

## Frontend Dockerfile

```dockerfile
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine AS runtime
RUN npm install -g serve
COPY --from=build /app/dist /app/dist
EXPOSE 3000
CMD ["serve", "-s", "/app/dist", "-l", "3000"]
```

Multi-stage build: dev dependencies and build tooling are discarded in the runtime image (~file size).

## Database Migrations

Using Alembic with async SQLAlchemy:

```bash
# Apply all pending migrations
alembic upgrade head

# Generate migration from model changes
alembic revision --autogenerate -m "description"

# Rollback last migration
alembic downgrade -1
```

## Health Check

```
GET /api/health
→ {"status": "ok", "version": "2.0.0"}
```

Exempt from rate limiting. Returns 200 when the app is running (DB/Redis may be down — degraded mode).
