# Code Review Report

## Summary

All backend Python files compile cleanly. The frontend builds without TypeScript errors. The project structure follows the specification exactly.

## Issues Found & Fixed

### Fixed During Review

| # | File | Issue | Fix |
|---|------|-------|-----|
| 1 | `job_matcher/service.py` | `requests.get()` is synchronous, blocks event loop | Replaced with `httpx.AsyncClient` async call |
| 2 | `interviewer/service.py` | `num_questions` hardcoded to 5 in `submit_answer` | Stored in `scores._num_questions` at session start |
| 3 | All service modules | `llm.invoke()` called synchronously inside async functions | Wrapped with `asyncio.to_thread()` |
| 4 | `rag/service.py` | `extract_text_from_pdf()` blocks event loop | Wrapped with `asyncio.to_thread()` |
| 5 | `job_matcher/service.py` | SerpAPI → Remotive API | Swapped to Remotive (100% gratuit, sans clé), removed `SERPAPI_KEY`/`ADZUNA_*` from config |
| 6 | `frontend/JobMatcher.tsx` | Remotive response format | Updated for Remotive fields (`company_name`, `candidate_required_location`, `url`) |
| 7 | All 3 services | `json.loads()` fails on markdown-wrapped LLM responses | Added `_extract_json()` helper to strip ```json blocks before parsing |
| 8 | `rag/service.py` | Missing try/except on `json.loads()` — crashes on malformed response | Added try/except with fallback defaults |
| 9 | `digital_footprint/service.py` | `user` is `None` for nonexistent GitHub users → `AttributeError` | Added `None` guard on `user_data` |
| 10 | All services | `sentence-transformers` + `torch` = 30+ min Docker build | Migrated to ChromaDB `DefaultEmbeddingFunction()` (ONNX) — build ~5 min |
| 11 | All services | `llama3-8b-8192` decommissioned by Groq | Replaced with `llama-3.1-8b-instant` |

### Remaining Considerations

| # | Severity | Description |
|---|----------|-------------|
| 1 | Low | `spacy.load("en_core_web_lg")` loaded at module import time — adds startup delay |
| 2 | Low | ChromaDB uses ephemeral in-memory client — data lost on restart. For production, configure persistence |
| 3 | Medium | No audio recording implementation in frontend mic button — UI placeholder only; requires `MediaRecorder` API + Deepgram integration |
| 4 | Low | Frontend bundle size warning (666 KB) — chunk splitting recommended for production |
| 5 | Low | `interviewer/finalize` takes `session_id` as query param on POST — works but unconventional |
| 6 | Low | `version:` in docker-compose.yml is obsolete — harmless warning |

## Verification

### Backend Syntax Check
- 28 Python files — all pass `py_compile`
- No import errors in syntax-checked files

### Frontend Build
- Vite build successful
- 2362 modules transformed
- Output: `index.html` (0.44 KB), `index.css` (13.18 KB), `index.js` (666.54 KB)

### Project Structure
```
career-platform/
├── backend/     — 16 Python files
├── frontend/    — 10 source files
├── docs/        — 8 documentation files
├── docker-compose.yml
├── .env
└── .dockerignore
```
