# Code Review Report

## Summary

All 41 backend Python files compile cleanly. The project has been refactored from a ChromaDB-based RAG to a PostgreSQL-native GraphRAG + Agentic AI architecture.

## Architecture Changes

| Before | After |
|--------|-------|
| ChromaDB (ephemeral vector store) | pgvector (persistent, IVFFlat index) |
| LangChain RecursiveCharacterTextSplitter | Custom section-aware chunking (10 patterns) |
| Simple vector search | Hybrid search (vector + TF-IDF, RRF fusion) |
| No knowledge graph | PostgreSQL relational graph (recursive CTEs) |
| Single LLM call | Agent orchestrator (resume_analyst → skill_gap) |
| ChromaDB collection per session | Dedicated tables (skill_nodes, skill_edges, resume_chunks) |
| `extract_text_from_pdf` sync | Wrapped in `asyncio.to_thread` |

## Issues Found & Fixed

### Fixed During Refactor

| # | File | Issue | Fix |
|---|------|-------|-----|
| 1 | `rag/service.py`, `graph/service.py` | `db.commit()` inside graph functions (partial writes) | Removed — caller manages transaction |
| 2 | `rag/service.py:95` | `uuid.UUID(int=0)` sentinel for uncommitted resume_id | `find_gaps_for_role(None, ...)` skips present_skills query |
| 3 | `interviewer/service.py:100` | `num_questions` drift (always +3) | Persisted in `InterviewSession.num_questions` column |
| 4 | `interviewer/router.py:39` | `finalize` used query param on POST | Changed to path param `/finalize/{session_id}` |
| 5 | `resume_analyst_agent.py:92`, `skill_gap_agent.py:96` | `import re` inside function body | Moved to top-level imports |
| 6 | `resume_analyst_agent.py:54` | `hash_text` import shadowed by local variable | Inlined `hashlib.sha256` directly |
| 7 | `skill_gap_agent.py:52` | `graph_ctx: GraphContext` should be `Optional[GraphContext]` | Added `Optional` |
| 8 | `rate_limiter.py:85` | `__import__("time").time()` | Top-level `import time` |
| 9 | `middleware/rate_limiter.py` | `/docs`, `/redoc`, `/openapi.json` hit rate limiter | Added to exempt list (`None`) |
| 10 | Various | Dead imports, unused regex, variables | 10 symbols removed |
| 11 | `entity_extractor.py:99-107` | O(n²) keyword scan | O(n) via `existing_set` + pre-computed `text_lower_all` |
| 12 | `database.py` | No trigram index for `ilike` on skill name | `pg_trgm` extension + GIN index |
| 13 | `rag/service.py:136` | Silent chunk truncation at 20 | Warning logged, constant `MAX_STORED_CHUNKS` |
| 14 | `rag/service.py:128-151` | Persistence errors silently swallowed | Collected in `warnings` list, surfaced in response |
| 15 | `rag/schemas.py` | No `warnings` field in response schema | Added `warnings: Optional[List[str]]` |

### Remaining Considerations

| # | Severity | Description |
|---|----------|-------------|
| 1 | Low | TF-IDF vectorizer rebuilt per `hybrid_search` call — cache IDF if scale grows |
| 2 | Low | spaCy model loaded lazily on first call (warm-up delay) |
| 3 | Low | `frontend/` microphone button is UI placeholder — no MediaRecorder integration |
| 4 | Low | Transcript or summary not exported to user after session completion |
| 5 | Low | `frontend/` package.json not reviewed for consistency |

## Verification

### Backend Syntax Check
- 41 Python files — all pass `py_compile`

### Project Structure
```
career-platform/
├── backend/     — 41 Python files
├── frontend/    — React + TypeScript + TailwindCSS
├── docs/        — 8 documentation files
├── docker-compose.yml
├── .env
└── .env.example
```
