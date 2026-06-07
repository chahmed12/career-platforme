# Infrastructure & Deployment

## Docker Compose

The application runs in 4 containers:

```yaml
services:
  postgres:    # PostgreSQL 15 (port 5432)
  redis:       # Redis 7-alpine (port 6379)
  backend:     # FastAPI (port 8000, hot-reload enabled)
  frontend:    # Vite dev server (port 3000)
```

### Volumes
- `postgres_data` — Persistent PostgreSQL storage

### Networks
- All containers share the default bridge network

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL async connection string | Yes |
| `REDIS_URL` | Redis connection string | Yes |
| `GROQ_API_KEY` | Groq API key for LLM access | Yes |
| `DEEPGRAM_API_KEY` | Deepgram key for STT | Optional |
| `DEEPGRAM_API_KEY` | Deepgram key for STT | Optional |
| `GITHUB_TOKEN` | GitHub personal access token | Yes |
| `SECRET_KEY` | Application secret key | Yes |

## Backend Dockerfile

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --default-timeout=300 --no-cache-dir -r requirements.txt
RUN python -m spacy download en_core_web_lg
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Frontend Dockerfile

```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package.json .
RUN npm install
COPY . .
RUN npm run build
CMD ["npx", "vite", "--host", "0.0.0.0", "--port", "3000"]
```

## Database Migrations

Using Alembic with async SQLAlchemy:

```bash
# Initialize migrations directory
alembic init alembic

# Generate migration from model changes
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

## Health Check

```
GET /api/health
→ {"status": "ok"}
```
