# AI Career Platform Documentation

## Overview

AI Career Platform is a comprehensive career assistance system powered by artificial intelligence. It consists of four integrated modules:

| Module | Description | API Endpoint |
|--------|-------------|-------------|
| **AI Resume Reviewer** (RAG) | Analyze resumes against job roles using Retrieval-Augmented Generation | `POST /api/resume/review` |
| **AI Interviewer** | Real-time multi-turn interview simulation with scoring | `POST /api/interviewer/*` |
| **Semantic Job Matcher** | NER-based skill extraction + vector similarity job matching | `POST /api/job-matcher/match` |
| **Digital Footprint Generator** | GitHub profile analysis with AI-generated summary | `POST /api/footprint/analyze` |

## Architecture

```
career-platform/
├── backend/                    # FastAPI Python backend
│   ├── app/
│   │   ├── main.py             # FastAPI app entry point
│   │   ├── core/               # Configuration, database, Redis
│   │   ├── middleware/         # Rate limiter (Token Bucket)
│   │   ├── modules/            # Feature modules (RAG, Interviewer, etc.)
│   │   └── models/             # SQLAlchemy ORM models
│   ├── alembic/                # Database migrations
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                   # React + TypeScript + TailwindCSS
│   ├── src/
│   │   ├── pages/              # 4 main page components
│   │   ├── api/                # Axios API client
│   │   └── App.tsx             # Tab-based navigation
│   └── Dockerfile
├── docker-compose.yml          # PostgreSQL + Redis + Backend + Frontend
└── .env                        # Environment variables
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend Framework | FastAPI (Python) |
| LLM | Groq API (via LangChain ChatGroq) |
| Vector DB | ChromaDB (session-scoped collections) |
| Embeddings | ChromaDB DefaultEmbeddingFunction (ONNX, all-MiniLM-L6-v2) |
| NLP | spaCy (en_core_web_lg) |
| Job Search | Remotive API (100% gratuit, sans clé) |
| Database | PostgreSQL (async via SQLAlchemy + asyncpg) |
| Cache / Rate Limiting | Redis |
| Frontend | React 18 + TypeScript + TailwindCSS |
| Containerization | Docker + Docker Compose |
