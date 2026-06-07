# Setup Guide

## Prerequisites

- Docker & Docker Compose (recommended)
- Python 3.11+ (for local development)
- Node.js 20+ (for frontend development)
- API keys: Groq, GitHub Token, Deepgram (Remotive est 100% gratuit sans clé)

## Quick Start (Docker)

### 1. Configure environment variables

Edit `.env` in the project root:

```env
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/careerdb
REDIS_URL=redis://redis:6379
GROQ_API_KEY=gsk_your_groq_api_key
DEEPGRAM_API_KEY=your_deepgram_api_key
GITHUB_TOKEN=ghp_your_github_token
SECRET_KEY=your-secret-key
```

> Remotive API ne nécessite aucune clé — 100% gratuit, idéal pour un projet étudiant.


### 2. Build and launch

```bash
docker-compose up --build
```

Services:
- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### 3. Run database migrations

```bash
docker-compose exec backend alembic upgrade head
```

## Local Development (without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies (use --default-timeout=300 if on slow network)
pip install --default-timeout=300 -r requirements.txt
python -m spacy download en_core_web_lg

# Start PostgreSQL and Redis (must be running locally)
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
