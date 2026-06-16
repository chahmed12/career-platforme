# Setup Guide

## Prerequisites

- Docker & Docker Compose (recommended)
- Python 3.11+ (for local development)
- Node.js 20+ (for frontend development)
- API keys: Groq, GitHub Token

## Quick Start (Docker)

### 1. Configure environment variables

Edit `.env` in the project root:

```env
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/careerdb
REDIS_URL=redis://redis:6379/0
GROQ_API_KEY=gsk_your_groq_api_key
GITHUB_TOKEN=ghp_your_github_token
SECRET_KEY=your-secret-key
```

> Remotive API ne nécessite aucune clé — 100% gratuit.

### 2. Build and launch

```bash
docker-compose up --build
```

Services:
- Backend API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Frontend: http://localhost:3000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### 3. Run database migrations

```bash
docker-compose exec backend alembic upgrade head
```

> Note: `init_db()` auto-creates tables on first startup via `Base.metadata.create_all`. Migrations are for production schema tracking.

## Local Development (without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_lg

# Start PostgreSQL (with pgvector) and Redis locally
# Update .env with local connection strings

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## API Documentation

FastAPI auto-generates OpenAPI docs at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
