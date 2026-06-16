# AI Career Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-20232A?style=flat-square&logo=react&logoColor=61DAFB)](https://react.dev)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-316192?style=flat-square&logo=postgresql&logoColor=white)](https://postgresql.org)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=flat-square&logo=redis&logoColor=white)](https://redis.io)
[![Docker](https://img.shields.io/badge/Docker-24-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)

**GraphRAG + Agentic AI career platform — containerized with Docker.**

| 🚀 **Frontend** | ⚙️ **Backend** | 🗄️ **Storage** | 🤖 **AI** |
|:---:|:---:|:---:|:---:|
| React 18 · Vite · TailwindCSS | FastAPI · Python 3.11 · SQLAlchemy 2.0 | PostgreSQL 16 + pgvector · Redis 7 | Groq (llama-3.1-8b) · spaCy · ONNX |

---

## Overview

AI Career Platform is a full-stack application that combines **GraphRAG** (graph-augmented retrieval) with **agentic AI** to provide intelligent career assistance. It features a PostgreSQL-native knowledge graph, hybrid search (vector + keyword), and a lightweight agent orchestrator.

| Module | Endpoint | Description |
|--------|----------|-------------|
| **Resume Reviewer** | `POST /api/resume/review` | Upload a PDF → GraphRAG analysis with ATS scoring, skill gap detection via knowledge graph |
| **AI Interviewer** | `POST /api/interviewer/*` | Multi-turn interview simulation with real-time competency scoring |
| **Semantic Job Matcher** | `POST /api/job-matcher/match` | Resume-to-job semantic matching across 10,000+ remote positions |
| **Digital Footprint** | `POST /api/footprint/analyze` | GitHub profile analysis with AI-generated professional summary |

---

## Architecture

```
┌──────────────┐     ┌──────────────────────────────────────────┐     ┌──────────────┐
│   Frontend   │────▶│              FastAPI Backend              │────▶│  PostgreSQL  │
│  localhost   │     │                                          │     │  + pgvector  │
│    :3001     │     │  ┌─────────┐  ┌──────────┐  ┌────────┐  │     │    :5432     │
└──────────────┘     │  │  RAG    │──│  Agents  │──│  Graph │  │     └──────────────┘
                     │  │ Pipeline│  │(analyst, │  │ Service│  │     ┌──────────────┐
                     │  │chunking,│  │  skill   │  │  CTE,  │  │────▶│    Redis     │
                     │  │hybrid   │  │   gap)   │  │entity  │  │     │    :6379     │
                     │  │ search  │  └──────────┘  │ extract│  │     └──────────────┘
                     │  └─────────┘                 └────────┘  │     ┌──────────────┐
                     │                                          │────▶│   Groq API   │
                     └──────────────────────────────────────────┘     │  (external)  │
                                                                      └──────────────┘
```

### Pipeline (Resume Review)

```
PDF Upload → Text Extraction → Section-Aware Chunking
    → Entity Extraction (spaCy + Groq)
    → Hybrid Search (vector cosine + TF-IDF RRF)
    → Knowledge Graph Enrichment (REQUIRED_FOR edges)
    → Graph Gap Analysis (recursive CTE, 3 hops)
    → Agent 1: Resume Analyst (ATS rubric)
    → Agent 2: Skill Gap Analyst (learning path)
    → Fusion → Persist (review + skills + chunks)
```

---

## Tech Stack

### Backend

| | Technology | Purpose |
|---|-----------|---------|
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="20" height="20"> | **Python 3.11** | Core language |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/fastapi/fastapi-original.svg" width="20" height="20"> | **FastAPI** | Async web framework with auto OpenAPI docs |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/postgresql/postgresql-original.svg" width="20" height="20"> | **PostgreSQL 16 + pgvector** | Database with IVFFlat-indexed embeddings |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/redis/redis-original.svg" width="20" height="20"> | **Redis 7** | LLM/embedding cache + rate limiting (allkeys-lru, 512 MB) |
| | **Groq** `llama-3.1-8b-instant` | Ultra-fast LLM inference for all AI agents |
| | **spaCy** `en_core_web_lg` | Entity recognition + keyword extraction |
| | **ChromaDB DefaultEmbeddingFunction** | ONNX-based embeddings (384d), no PyTorch |
| | **PostgreSQL relational graph** | Recursive CTEs for skill gap analysis (3 hops) |
| | **PyMuPDF** | PDF text extraction |
| | **structlog + OpenTelemetry** | Structured logging and instrumentation |
| | **Hybrid Search** | Cosine similarity + TF-IDF (RRF, k=60, α=0.7) |
| | **Custom Agent Orchestrator** | Sequential agents with error isolation |

### Frontend

| | Technology | Purpose |
|---|-----------|---------|
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/react/react-original.svg" width="20" height="20"> | **React 18 + TypeScript 5** | SPA with type safety |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/vitejs/vitejs-original.svg" width="20" height="20"> | **Vite 5** | Fast dev server and optimized builds |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/tailwindcss/tailwindcss-original.svg" width="20" height="20"> | **TailwindCSS 3** | Utility-first dark-themed UI |
| | **Recharts** | Score visualizations and language distribution |
| | **Axios** | Typed API client |
| | **Lucide React** | Consistent icon set |
| | **react-dropzone** | Drag-and-drop PDF upload |

---

## Quick Start

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- A [Groq API key](https://console.groq.com) (free tier: 30 req/min)
- A [GitHub personal access token](https://github.com/settings/tokens)

### 1. Clone & Configure

```bash
git clone <repo-url> career-platform
cd career-platform
cp .env.example .env
```

Edit `.env`:

```env
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/careerdb
REDIS_URL=redis://redis:6379/0
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GITHUB_TOKEN=github_pat_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
SECRET_KEY=generate-a-random-secret
```

### 2. Launch

```bash
docker compose up -d
```

| Service | Port | URL |
|---------|------|-----|
| **Frontend** | `3001` | http://localhost:3001 |
| **Backend API** | `8000` | http://localhost:8000 |
| **Swagger UI** | `8000` | http://localhost:8000/docs |
| **PostgreSQL** | `5432` | — |
| **Redis** | `6379` | — |

### 3. Verify

```bash
curl http://localhost:8000/api/health
# → {"status": "ok", "version": "2.0.0"}
```

---

## API Reference

### Health Check

```http
GET /api/health
```

```json
{"status": "ok", "version": "2.0.0"}
```

### Resume Review

Analyze a PDF resume against a target job role using GraphRAG + agentic AI.

```http
POST /api/resume/review
Content-Type: multipart/form-data

file=@resume.pdf
job_role=Senior Software Engineer
```

```json
{
  "session_id": "a1b2c3d4-...",
  "overall_score": 78,
  "ats_score": 65,
  "strengths": ["Strong Python and FastAPI background"],
  "weaknesses": ["No cloud architecture experience"],
  "gaps": ["Missing Kubernetes knowledge"],
  "improvement_suggestions": ["Add quantifiable achievements"],
  "skill_analysis": {
    "gap_analysis": [
      {
        "skill": "Kubernetes",
        "importance": "critical",
        "current_proficiency": "none",
        "learning_resources": ["Kubernetes Official Docs", "KodeKloud"],
        "estimated_time": "6 weeks",
        "alternative_skills": ["Docker Swarm"]
      }
    ],
    "overall_readiness": "medium",
    "recommended_focus": "Focus on container orchestration...",
    "learning_path_summary": "Docker → Kubernetes → Helm"
  },
  "processed_in_ms": 4850,
  "warnings": []
}
```

Constraints:
- File: PDF only, max 10 MB
- `job_role`: max 255 characters

### AI Interviewer

Multi-turn structured interview with real-time scoring.

```http
POST /api/interviewer/start
Content-Type: application/json

{
  "user_id": "user123",
  "job_role": "Python Developer",
  "num_questions": 5
}
```

```json
{
  "session_id": "a1b2c3d4-...",
  "question_text": "Tell me about a challenging project you worked on."
}
```

```http
POST /api/interviewer/submit
Content-Type: application/json

{
  "session_id": "a1b2c3d4-...",
  "answer_text": "I led a microservices migration..."
}
```

```http
POST /api/interviewer/finalize/a1b2c3d4-...
```

```json
{
  "overall_score": 77.5,
  "competency_scores": {
    "technical": 80,
    "communication": 75,
    "problem_solving": 78,
    "enthusiasm": 77
  },
  "narrative": "The candidate demonstrated strong technical depth...",
  "suggestions": ["Structure answers using the STAR method"]
}
```

Scores are evaluated on 4 competencies (0–100): `technical`, `communication`, `problem_solving`, `enthusiasm`.

### Semantic Job Matcher

Match resume text against live remote jobs from Remotive API.

```http
POST /api/job-matcher/match
Content-Type: application/json

{
  "resume_text": "Python developer with FastAPI and Docker experience",
  "location": ""
}
```

```json
{
  "session_id": "a1b2c3d4-...",
  "matched_jobs": [
    {
      "title": "Senior Python Developer",
      "company_name": "Tech Corp",
      "description": "...",
      "url": "https://remotive.com/...",
      "candidate_required_location": "Remote",
      "similarity_score": 0.87
    }
  ]
}
```

No LLM required — purely semantic embedding matching via cosine similarity.

### Digital Footprint

Analyze a GitHub profile via REST + GraphQL APIs.

```http
POST /api/footprint/analyze
Content-Type: application/json

{
  "username": "octocat"
}
```

```json
{
  "professional_summary": "Full-stack developer with 5+ years...",
  "technical_strengths": ["Python", "Docker", "System Design"],
  "top_languages": ["Python", "JavaScript", "TypeScript"],
  "profile_improvements": ["Pin your best projects", "Add README documentation"]
}
```

---

## Project Structure

```
career-platform/
├── docker-compose.yml          # 4-service orchestration (pgvector, Redis, backend, frontend)
├── .env                        # Environment variables (gitignored)
│
├── backend/
│   ├── Dockerfile              # Python 3.11-slim with healthcheck
│   ├── requirements.txt
│   ├── alembic/                # Database migrations
│   └── app/
│       ├── main.py             # FastAPI entry point, lifespan, routers
│       ├── core/               # Config (pydantic-settings), database, Redis client
│       ├── agents/             # Agentic AI (resume analyst, skill gap, orchestrator)
│       ├── graph/              # Knowledge graph (entity extraction, graph service)
│       ├── rag/                # RAG pipeline (chunking, embeddings, hybrid search, cache)
│       ├── middleware/         # Token bucket rate limiter (Lua-backed)
│       ├── models/             # SQLAlchemy ORM (7 tables)
│       └── modules/            # Feature modules
│           ├── rag/            # Resume Reviewer router + service
│           ├── interviewer/    # AI Interviewer
│           ├── job_matcher/    # Semantic Job Matcher
│           └── digital_footprint/  # GitHub Profile Analyzer
│
└── frontend/
    ├── Dockerfile              # Multi-stage: Node 20 build → serve static
    └── src/
        ├── App.tsx             # Tab-based navigation
        ├── api/client.ts       # Axios client
        └── pages/              # 4 page components
```

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **pgvector over dedicated vector DB** | Zero additional service, unified backups via PostgreSQL. IVFFlat index for performance. |
| **Relational graph via PostgreSQL CTE** over Neo4j | No extra service dependency. Recursive CTEs support up to 3 hops (configurable via `GRAPH_MAX_HOPS`). |
| **Custom agent orchestrator** over LangGraph | Avoids heavy dependency (~200 KB), full control over state serialization, direct Pydantic typing. |
| **ONNX over PyTorch** | `all-MiniLM-L6-v2` via ONNX runtime — 5 min Docker build instead of 30+, zero CUDA dependency. |
| **Section-aware chunking** over generic text splitting | Respects resume section boundaries (education, experience, skills, etc.) — no cross-section mixing. |
| **Hybrid search (RRF)** over pure vector | Catches keyword matches TF-IDF would find but vector similarity might miss (e.g., acronyms, exact phrases). |
| **Sequantial agents** over parallel | Skill gap agent depends on entities extracted by resume analyst — sequential avoids duplicating context. |
| **ChromaDB DefaultEmbeddingFunction** | Already present via existing dependency, no additional model download, 384d vectors. |

---

## Rate Limiting

Token bucket algorithm backed by Redis (atomic Lua script).

| Route | Capacity | Refill Rate |
|-------|----------|-------------|
| Default (all routes) | 10 tokens | 2 tokens/s |
| `/api/interviewer/submit` | 5 tokens | 0.5 tokens/s |
| `/api/resume/review` | 3 tokens | 0.2 tokens/s |
| `/docs`, `/redoc`, `/openapi.json`, `/api/health` | — | Exempt |

When exceeded, returns `429 Too Many Requests` with a `Retry-After` header. Falls back to degraded mode if Redis is unavailable.

---

## Docker Commands

| Command | Description |
|---------|-------------|
| `docker compose up -d` | Start all services in background |
| `docker compose down` | Stop and remove containers |
| `docker compose logs -f backend` | Follow backend logs |
| `docker compose restart backend` | Restart backend only |
| `docker compose exec backend alembic upgrade head` | Run database migrations |

---

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | Yes | `postgresql+asyncpg://user:password@postgres:5432/careerdb` | PostgreSQL with pgvector |
| `REDIS_URL` | Yes | `redis://redis:6379/0` | Redis connection |
| `GROQ_API_KEY` | Yes | — | Groq API key (starts with `gsk_`) |
| `GITHUB_TOKEN` | Yes | — | GitHub PAT (`repo` + `user` scopes) |
| `SECRET_KEY` | No | `dev-key-change-in-production` | Application secret |
| `EMBEDDING_MODEL` | No | `all-MiniLM-L6-v2` | ONNX embedding model |
| `LLM_MODEL` | No | `llama-3.1-8b-instant` | Groq model name |
| `CHUNK_SIZE` | No | `800` | Resume chunk character size |
| `LLM_TIMEOUT` | No | `60` | LLM call timeout in seconds |
| `CORS_ORIGINS` | No | `http://localhost:3001` | Allowed CORS origins (comma-separated) |
| `CACHE_TTL_SECONDS` | No | `3600` | LLM/embedding cache TTL |

---

## Troubleshooting

**Backend won't start**
- Ensure `.env` has a valid `GROQ_API_KEY`
- Check `docker compose logs backend` for details
- Run `docker compose down && docker compose up -d` for a clean restart

**Frontend shows blank page**
- Check browser console (F12) for CORS or API errors
- Ensure `VITE_API_URL` in frontend environment matches backend port

**Resume review returns `skill_analysis: null`**
- Knowledge graph may not have data for the given job role yet
- The graph is populated incrementally as resumes are reviewed

**Footprint returns empty data**
- Verify `GITHUB_TOKEN` is valid with `repo` and `user` scopes
- Groq response may include markdown-wrapped JSON (automatically handled)

**Job Matcher returns no results**
- Remotive API may be temporarily unavailable
- Verify resume text is not empty

---

## License

MIT
