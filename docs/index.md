# AI Career Platform Documentation

## Overview

AI Career Platform is a comprehensive career assistance system powered by artificial intelligence. It consists of four integrated modules:

| Module | Description | API Endpoint |
|--------|-------------|-------------|
| **AI Resume Reviewer** (RAG) | Analyze resumes against job roles using GraphRAG + Agentic AI | `POST /api/resume/review` |
| **AI Interviewer** | Real-time multi-turn interview simulation with scoring | `POST /api/interviewer/*` |
| **Semantic Job Matcher** | NER-based skill extraction + vector similarity job matching | `POST /api/job-matcher/match` |
| **Digital Footprint Generator** | GitHub profile analysis with AI-generated summary | `POST /api/footprint/analyze` |

## Architecture

```
career-platform/
├── backend/                    # FastAPI Python backend
│   ├── app/
│   │   ├── main.py             # FastAPI app entry point
│   │   ├── core/               # Config, database (pgvector), Redis
│   │   ├── agents/             # Agentic AI (resume_analyst, skill_gap, orchestrator)
│   │   ├── graph/              # Knowledge graph (entity_extractor, graph_service)
│   │   ├── rag/                # RAG pipeline (chunking, embedding, hybrid_search, cache)
│   │   ├── middleware/         # Rate limiter (token bucket Lua script)
│   │   ├── models/             # SQLAlchemy ORM models
│   │   └── modules/            # Feature modules (RAG, Interviewer, etc.)
│   ├── alembic/                # Database migrations
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                   # React + TypeScript + TailwindCSS
│   └── Dockerfile
├── docker-compose.yml          # pgvector/pg16 + Redis 7 + Backend + Frontend
└── .env
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend Framework | FastAPI (Python) |
| LLM | Groq API (via LangChain ChatGroq, `llama-3.1-8b-instant`) |
| Vector Storage | pgvector (PostgreSQL extension, IVFFlat index) |
| Knowledge Graph | PostgreSQL relational graph (recursive CTEs, up to 3 hops) |
| Embeddings | ChromaDB DefaultEmbeddingFunction (ONNX, all-MiniLM-L6-v2, 384d) |
| Agent Orchestration | Custom lightweight orchestrator (sequential agent pipeline) |
| Hybrid Search | Vector cosine + TF-IDF keyword fusion via RRF (alpha=0.7) |
| NLP | spaCy (en_core_web_lg) + Groq LLM entity extraction |
| Job Search | Remotive API (100% gratuit, sans clé) |
| Database | PostgreSQL 16 + pgvector (async via SQLAlchemy + asyncpg) |
| Cache / Rate Limiting | Redis 7 (allkeys-lru, 512 MB max) |
| Frontend | React 18 + TypeScript + TailwindCSS + Vite |
| Containerization | Docker + Docker Compose |
| Monitoring | structlog + OpenTelemetry (FastAPI instrumentation) |
