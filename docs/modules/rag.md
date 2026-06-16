# Module: AI Resume Reviewer (GraphRAG + Agentic AI)

## Endpoint

**`POST /api/resume/review`**

## Description

Analyzes a resume (PDF only) against a target job role using a GraphRAG pipeline with agentic AI. The system extracts text, performs section-aware chunking, extracts entities (skills), enriches a knowledge graph, runs hybrid search (vector + keyword), then deploys two sequential AI agents (resume analyst + skill gap analyst) to produce a structured evaluation.

## Request

- `file`: PDF file (multipart/form-data, max 10 MB)
- `job_role`: Target job role string (form field, max 255 chars)

## Response

```json
{
  "session_id": "uuid-string",
  "overall_score": 78,
  "ats_score": 65,
  "strengths": ["Strong technical background in Python and FastAPI"],
  "weaknesses": ["Missing leadership examples"],
  "gaps": ["No cloud computing experience mentioned"],
  "improvement_suggestions": ["Add quantifiable achievements"],
  "skill_analysis": {
    "gap_analysis": [
      {
        "skill": "Kubernetes",
        "importance": "critical",
        "current_proficiency": "none",
        "learning_resources": ["Kubernetes Official Docs", "KodeKloud"],
        "estimated_time": "6 weeks",
        "alternative_skills": ["Docker Swarm", "Nomad"]
      }
    ],
    "overall_readiness": "medium",
    "recommended_focus": "Focus on cloud-native technologies...",
    "learning_path_summary": "Docker → Kubernetes → Helm → Istio"
  },
  "processed_in_ms": 4850,
  "warnings": []
}
```

## Pipeline

```
PDF Upload (max 10MB, application/pdf only)
    → Text Extraction (PyMuPDF fitz, in asyncio.to_thread)
    → Section-Aware Chunking (10 section patterns, chunk_size=800, overlap=160)
    → Entity Extraction (spaCy NER + Groq LLM, hybrid)
    → Hybrid Search (vector cosine + TF-IDF keyword, RRF fusion, alpha=0.7, top_k=8)
    → Knowledge Graph Enrichment (skill_nodes, skill_edges, REQUIRED_FOR relations)
    → Graph Gap Analysis (recursive CTE, up to 3 hops)
    → Agent Context Assembly
    → Agent 1: Resume Analyst (Groq LLM, ATS rubric, cached)
    → Agent 2: Skill Gap Analyst (Groq LLM, graph context, cached)
    → Fusion: Merge results into final response
    → Persist: review + skills + chunks in PostgreSQL
```

## Agent Orchestration

Two agents run sequentially (not parallel):

### Resume Analyst (`resume_analyst_agent.py`)
- System prompt: ATS specialist rubric with 6 scoring dimensions
- Evaluates: overall_score (0-100), ats_score (0-100), strengths, weaknesses, gaps, improvement_suggestions
- LLM: `ChatGroq` with `llama-3.1-8b-instant`
- JSON parsing with markdown code block stripping + fallback defaults
- Results cached in Redis (SHA256 key, `CACHE_TTL_SECONDS` = 3600)

### Skill Gap Analyst (`skill_gap_agent.py`)
- Only runs when graph context has missing skills (otherwise SKIPPED)
- Prioritizes gaps by importance (critical/important/nice_to_have)
- Generates learning resources, time estimates, alternative skills
- Falls back to template when JSON parsing fails

### Orchestrator (`orchestrator.py`)
- Sequential: resume_analyst → skill_gap (skill_gap depends on analyst's entities)
- Trace logging with timing per agent
- Error aggregation: agent failures don't crash the pipeline

## Knowledge Graph

### Entities (entity_extractor.py)
- Hybrid approach: spaCy NER (`en_core_web_lg`) + Groq LLM extraction
- 100+ predefined `TECH_SKILL_KEYWORDS` (languages, frameworks, tools, platforms)
- Merged deduplicated result

### Graph Operations (graph_service.py)
- `find_or_create_skill`: Upsert by case-insensitive name (GIN trigram indexed)
- `link_skills`: Create edges with relation type + weight
- `link_resume_to_skills`: Associate resume with all extracted skills + role
- `enrich_skill_graph_from_job_role`: Create `REQUIRED_FOR` edges from skills → role
- `find_gaps_for_role`: Recursive CTE up to 3 hops, returns `GraphContext`

## Chunking Strategy

Custom section-aware chunker (not LangChain's `RecursiveCharacterTextSplitter`):

- 10 section patterns: education, experience, skills, projects, certifications, summary, languages, publications, awards, interests
- Lines before the first detected section → `summary`
- Each section chunked independently (no cross-section mixing)
- `chunk_size=800` chars, `chunk_overlap=160` (20%)
- Break at newlines first, then sentence boundaries
- Metadata: section type, word count, char count

## Hybrid Search

| Component | Method | Weight |
|-----------|--------|--------|
| Vector | Cosine similarity (all-MiniLM-L6-v2, 384d) | α = 0.7 |
| Keyword | TF-IDF (unigrams + bigrams, English stop words) | 1 − α = 0.3 |

Fusion via Reciprocal Rank Fusion (RRF) with k=60:
```
score = α * 1/(k + rank_vec) + (1-α) * 1/(k + rank_kw)
```

## Caching

| Cache | Key | TTL |
|-------|-----|-----|
| LLM responses | `career:llm:{sha256(query_type + text_hash)}` | `CACHE_TTL_SECONDS` (3600) |
| Single embeddings | `career:emb:{sha256(text[:200])}` | `CACHE_TTL_SECONDS` |

## Implementation Notes

- All LLM calls wrapped in `asyncio.to_thread` to avoid event loop blocking
- spaCy model loaded lazily on first call (within `asyncio.to_thread`)
- Graph operations use `db.flush()` internally; caller manages transaction with `db.commit()`
- Persistence errors (skill linking, chunk storage) collected as warnings, don't block response
- Embeddings limited to first 20 chunks for storage (warning logged when truncated)
