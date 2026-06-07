<div align="center">

# AI Career Platform

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com)
[![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logo=groq&logoColor=white)](https://console.groq.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-6366F1?style=for-the-badge&logo=chromadb&logoColor=white)](https://www.trychroma.com)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![ONNX](https://img.shields.io/badge/ONNX-005CED?style=for-the-badge&logo=onnx&logoColor=white)](https://onnx.ai)
[![spaCy](https://img.shields.io/badge/spaCy-09A3D5?style=for-the-badge&logo=spacy&logoColor=white)](https://spacy.io)

**An intelligent career platform powered by Groq LLMs, semantic search, and RAG — containerized with Docker.**

</div>

---

## Features

| Module | Endpoint | Description |
|--------|----------|-------------|
| **Resume Reviewer** | `POST /api/resume/review` | Upload a PDF resume + target role → AI analysis with scores, strengths, weaknesses, gaps, and improvement suggestions |
| **AI Interviewer** | `POST /api/interviewer/start` | Start a structured interview simulation for any job role |
| | `POST /api/interviewer/submit` | Submit answers and receive real-time scoring + next questions |
| | `POST /api/interviewer/finalize` | Generate a final interview report |
| **Semantic Job Matcher** | `POST /api/job-matcher/match` | Paste resume text → semantic search across 10,000+ remote jobs from Remotive API |
| **Digital Footprint** | `POST /api/footprint/analyze` | Enter a GitHub username → analyze public repos + pinned items via Groq |

---

## Tech Stack

### Backend

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Framework** | [FastAPI](https://fastapi.tiangolo.com) | Async Python web framework with automatic OpenAPI docs |
| **LLM Provider** | [Groq](https://console.groq.com) (`llama-3.1-8b-instant`) | Ultra-fast inference for resume review, interview, and footprint analysis |
| **Vector DB** | [ChromaDB](https://www.trychroma.com) + [ONNX](https://onnx.ai) (`all-MiniLM-L6-v2`) | Embeddings for resume RAG and job matching — no PyTorch needed |
| **Database** | [PostgreSQL](https://www.postgresql.org) 15 | Persistent storage for reviews, sessions, and job matches |
| **Cache / Rate Limiter** | [Redis](https://redis.io) 7 | Token bucket rate limiting per user |
| **NLP** | [spaCy](https://spacy.io) (`en_core_web_lg`) | Text preprocessing and entity extraction |
| **PDF** | PyMuPDF | Text extraction from PDF resumes |
| **Async HTTP** | httpx | GitHub API and Remotive API calls |

### Frontend

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Framework** | [React](https://react.dev) 18 + [TypeScript](https://www.typescriptlang.org) 5 | SPA with type safety |
| **Build** | [Vite](https://vitejs.dev) 5 | Fast dev server and optimized builds |
| **Styling** | [Tailwind CSS](https://tailwindcss.com) 3 | Utility-first dark-themed UI |
| **Charts** | [Recharts](https://recharts.org) | Score visualizations and language distribution |
| **HTTP** | [Axios](https://axios-http.com) | API client with typed responses |
| **Icons** | [Lucide React](https://lucide.dev) | Consistent icon set |
| **File Upload** | [react-dropzone](https://react-dropzone.js.org) | Drag-and-drop PDF/TXT upload |

---

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Frontend   │────▶│   FastAPI    │────▶│  PostgreSQL  │
│  localhost   │     │  localhost   │     │   :5432      │
│    :3000     │     │    :8000     │     └──────────────┘
└──────────────┘     │              │     ┌──────────────┐
                     │   Backend    │────▶│    Redis     │
                     │              │     │   :6379      │
                     │              │     └──────────────┘
                     │              │     ┌──────────────┐
                     │              │────▶│   Groq API   │
                     │              │     │  (external)  │
                     │              │     └──────────────┘
                     │              │     ┌──────────────┐
                     │              │────▶│  ChromaDB    │
                     │              │     │  (in-memory) │
                     └──────────────┘     └──────────────┘
```

---

## Quick Start

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Docker Compose](https://docs.docker.com/compose/) (included with Docker Desktop)
- A [Groq API key](https://console.groq.com) (free tier: 30 req/min)
- A [GitHub personal access token](https://github.com/settings/tokens) (`repo` and `user` scopes)

### 1. Clone

```bash
git clone <repo-url> career-platform
cd career-platform
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your keys:

```env
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/careerdb
REDIS_URL=redis://redis:6379/0
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GITHUB_TOKEN=github_pat_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DEEPGRAM_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
SECRET_KEY=your-secret-key-here
```

### 3. Launch

```bash
docker compose up -d
```

This starts 4 services:
| Service | Port | URL |
|---------|------|-----|
| **Frontend** | `3000` | http://localhost:3000 |
| **Backend** | `8000` | http://localhost:8000/docs |
| **PostgreSQL** | `5432` | — |
| **Redis** | `6379` | — |

### 4. Verify

```bash
curl http://localhost:8000/api/health
# → {"status":"ok"}
```

Open http://localhost:3000 in your browser.

---

## API Reference

### Health Check

```http
GET /api/health
```
```json
{"status": "ok"}
```

---

### Resume Review

Analyze a PDF resume against a target job role.

```http
POST /api/resume/review
Content-Type: multipart/form-data

file=@resume.pdf
job_role=Software Engineer
```

```json
{
  "session_id": "uuid",
  "overall_score": 78,
  "ats_score": 65,
  "strengths": ["Strong Python skills", "Docker experience"],
  "weaknesses": ["No cloud experience mentioned"],
  "gaps": ["Missing CI/CD knowledge"],
  "improvement_suggestions": ["Add a projects section", "Quantify achievements"]
}
```

**How it works:**
1. PDF text extracted via PyMuPDF
2. Text split into overlapping chunks (1000 chars, 100 overlap)
3. Chunks embedded via ChromaDB ONNX (all-MiniLM-L6-v2)
4. Most relevant chunks retrieved via semantic similarity
5. Context + job role sent to Groq (`llama-3.1-8b-instant`)
6. Structured JSON evaluation returned and persisted in PostgreSQL

---

### AI Interviewer

Start a structured interview:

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
  "session_id": "uuid",
  "question_text": "Tell me about your experience with Python.",
  "audio_url": null
}
```

Submit an answer:

```http
POST /api/interviewer/submit
Content-Type: application/json

{
  "session_id": "uuid",
  "answer_text": "I have 5 years of Python experience..."
}
```

Finalize and get report:

```http
POST /api/interviewer/finalize?session_id=uuid
```

**How it works:**
- Each session maintains a conversation history stored in PostgreSQL
- Groq generates questions, scores answers in real-time (technical, communication, problem-solving, enthusiasm)
- Token bucket rate limiter (Redis) allows 5 submits/min per user
- Final report summarized by Groq from accumulated scores

---

### Semantic Job Matcher

Match resume text against live remote jobs:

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
  "session_id": "uuid",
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

**How it works:**
1. Fetches up to 50 jobs from Remotive API (`GET /remote-jobs?search={skills}&limit=50`)
2. Embeds both resume and job descriptions via ChromaDB ONNX
3. Computes cosine similarity using scikit-learn
4. Returns top 10 jobs ranked by relevance
5. **No Groq needed** — purely semantic embedding matching

---

### Digital Footprint

Analyze a GitHub profile:

```http
POST /api/footprint/analyze
Content-Type: application/json

{
  "username": "octocat"
}
```

```json
{
  "professional_summary": "GitHub profile analysis for octocat.",
  "technical_strengths": ["Python", "Docker", "Kubernetes"],
  "top_languages": ["Python", "Go", "TypeScript"],
  "profile_improvements": [
    "Add more pinned repositories",
    "Write detailed README files"
  ]
}
```

**How it works:**
1. Fetches 20 most recent repos via GitHub REST API
2. Queries 6 pinned repos via GitHub GraphQL API
3. Sends profile data + repo context to Groq for analysis
4. Structured JSON extracted from LLM response (strips ```json``` blocks automatically)

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | PostgreSQL async connection string |
| `REDIS_URL` | Yes | Redis connection string |
| `GROQ_API_KEY` | Yes | Groq API key (starts with `gsk_`) |
| `GITHUB_TOKEN` | Yes | GitHub PAT with `repo` and `user` scopes |
| `DEEPGRAM_API_KEY` | No | Deepgram API key (for voice features) |
| `SECRET_KEY` | No | Application secret key |

---

## Project Structure

```
career-platform/
├── docker-compose.yml          # 4-service Docker orchestration
├── .env                        # Environment variables (gitignored)
├── .gitignore
│
├── backend/
│   ├── Dockerfile              # Python 3.11-slim + pip deps
│   ├── requirements.txt        # Python dependencies
│   └── app/
│       ├── main.py             # FastAPI app + middleware + routers
│       ├── core/
│       │   ├── config.py       # Pydantic Settings
│       │   ├── database.py     # SQLAlchemy async engine
│       │   └── redis_client.py # Redis async client
│       ├── middleware/
│       │   └── rate_limiter.py # Token bucket (Redis-backed)
│       ├── models/
│       │   └── db_models.py    # SQLAlchemy ORM models
│       └── modules/
│           ├── rag/            # Resume Reviewer (RAG pipeline)
│           ├── interviewer/    # AI Interviewer
│           ├── job_matcher/    # Semantic Job Matcher
│           └── digital_footprint/  # GitHub Profile Analyzer
│
└── frontend/
    ├── Dockerfile              # Node 20 + Vite build
    ├── package.json
    ├── vite.config.ts
    ├── tailwind.config.js
    └── src/
        ├── App.tsx             # Tab navigation
        ├── api/client.ts       # Axios API client + TypeScript types
        └── pages/
            ├── ResumeReviewer.tsx
            ├── Interviewer.tsx
            ├── JobMatcher.tsx
            └── DigitalFootprint.tsx
```

---

## Docker Commands

| Command | Description |
|---------|-------------|
| `docker compose up -d` | Start all services in background |
| `docker compose down` | Stop and remove all containers |
| `docker compose logs -f` | Follow all logs |
| `docker compose logs backend -f` | Follow backend logs only |
| `docker compose restart backend` | Restart backend service |
| `docker compose exec backend python ...` | Run commands inside backend |
| `docker compose build --no-cache backend` | Rebuild backend from scratch |

---

## Rate Limiting

The platform uses a **token bucket algorithm** backed by Redis:

| Route | Capacity | Refill Rate |
|-------|----------|-------------|
| Default | 10 tokens | 2 tokens/sec |
| `/api/interviewer/submit` | 5 tokens | 0.5 tokens/sec |
| `/api/health` | Unlimited | — |

When exceeded, returns `429 Too Many Requests` with a `Retry-After` header.

---

## Key Decisions

- **ONNX > PyTorch**: `all-MiniLM-L6-v2` via ChromaDB ONNX runtime — same quality as sentence-transformers but 5 min Docker build instead of 30+ min, zero CUDA dependency
- **Remotive API**: 100% free, no API key required, pure remote jobs — replaces paid job board APIs
- **Asyncio**: All LLM calls wrapped in `asyncio.to_thread` to avoid blocking the event loop
- **Groq `llama-3.1-8b-instant`**: Fastest available model on Groq (replaces the decommissioned `llama3-8b-8192`)
- **JSON extraction**: LLM responses often wrap JSON in markdown code blocks — `_extract_json()` strips them automatically before parsing

---

## Troubleshooting

**Backend won't start**
- Ensure `.env` has valid `GROQ_API_KEY` (starts with `gsk_`)
- Check `docker compose logs backend` for errors
- Run `docker compose down && docker compose up -d` for a full restart

**Frontend shows blank page**
- Check the browser console (F12) for CORS errors
- Ensure frontend's `VITE_API_URL` matches the backend port
- Run `docker compose restart frontend`

**Footprint returns empty strengths/languages**
- The Groq response may be wrapped in ```json blocks (our `_extract_json` handles this)
- Verify `GITHUB_TOKEN` is valid and has `repo` and `user` scopes

**Job Matcher returns no results**
- Remotive API may be temporarily unavailable
- Check that resume text is not empty

---

## License

MIT
