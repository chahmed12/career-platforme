# Database Schema

## Extensions

| Extension | Purpose |
|-----------|---------|
| `vector` | pgvector — vector similarity search (IVFFlat index on embeddings) |
| `pg_trgm` | Trigram index for `ilike` queries on skill names |

## Tables

### resume_reviews

Stores results from the AI Resume Reviewer.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID (PK) | Primary key |
| `session_id` | UUID (unique) | Unique session identifier |
| `filename` | VARCHAR(255) | Uploaded file name |
| `job_role` | VARCHAR(255) | Target job role |
| `overall_score` | INTEGER | Overall resume score (0-100) |
| `ats_score` | INTEGER | ATS compatibility score (0-100) |
| `strengths` | JSON | List of identified strengths |
| `weaknesses` | JSON | List of identified weaknesses |
| `gaps` | JSON | List of missing skills/experience |
| `improvement_suggestions` | JSON | List of improvement suggestions |
| `raw_text` | TEXT | First 5000 chars of extracted resume text |
| `embedding` | FLOAT[] | pgvector embedding of the resume |
| `created_at` | DATETIME | Creation timestamp |

Relationships: `skills` → `skill_nodes` (many-to-many via `resume_skills`)
Related: `chunks` → `resume_chunks` (one-to-many)

### interview_sessions

Stores active and completed interview sessions.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID (PK) | Primary key |
| `user_id` | VARCHAR(255) | User identifier |
| `job_role` | VARCHAR(255) | Job role being interviewed for |
| `num_questions` | INTEGER | Total question count for the session |
| `conversation_history` | JSON | Array of `{role, content}` messages |
| `scores` | JSON | Cumulative scores per competency (list[int] per key) |
| `status` | VARCHAR(20) | `active` or `completed` |
| `created_at` | DATETIME | Creation timestamp |

### job_match_results

Stores job matching results.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID (PK) | Primary key |
| `session_id` | UUID | Session identifier |
| `resume_text` | TEXT | Original resume text |
| `matched_jobs` | JSON | Ranked list of matched jobs |
| `created_at` | DATETIME | Creation timestamp |

### skill_nodes

Knowledge graph nodes — each skill or role is a node.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID (PK) | Primary key |
| `name` | VARCHAR(255) | Skill name (unique, GIN-trigram indexed) |
| `category` | VARCHAR(100) | `technical`, `soft`, `role`, etc. |
| `aliases` | JSON | Alternative names for the skill |
| `embedding` | FLOAT[] | pgvector embedding of the skill |
| `metadata` | JSON | Arbitrary metadata |
| `created_at` | DATETIME | Creation timestamp |

Indexes: `ix_skill_nodes_name` (B-tree), `ix_skill_nodes_name_trgm` (GIN trigram for ilike).

### skill_edges

Knowledge graph edges — relationships between skills.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID (PK) | Primary key |
| `source_id` | UUID (FK → skill_nodes) | Source skill |
| `target_id` | UUID (FK → skill_nodes) | Target skill |
| `relation_type` | VARCHAR(50) | `REQUIRED_FOR`, `ALTERNATIVE_TO`, `PREREQUISITE_FOR`, `ENHANCES`, `RELATED_TO` |
| `weight` | FLOAT | Edge weight (default 1.0) |
| `created_at` | DATETIME | Creation timestamp |

Unique constraint: `(source_id, target_id, relation_type)`

### resume_skills

Many-to-many association between `resume_reviews` and `skill_nodes`.

| Column | Type | Description |
|--------|------|-------------|
| `resume_review_id` | UUID (FK) | Resume review |
| `skill_node_id` | UUID (FK) | Skill node |
| `relevance_score` | FLOAT | How relevant this skill is to the review |
| `context` | TEXT | Where in the resume this skill was found |

### resume_chunks

Individual chunks of extracted resume text with embeddings.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID (PK) | Primary key |
| `resume_id` | UUID (FK → resume_reviews) | Parent resume review |
| `section_type` | VARCHAR(50) | Section label (education, experience, skills, etc.) |
| `chunk_index` | INTEGER | Order within the resume |
| `content` | TEXT | Chunk text (max 1000 chars) |
| `embedding` | FLOAT[] | pgvector embedding (IVFFlat indexed) |
| `metadata` | JSON | Section, word_count, char_count |
| `created_at` | DATETIME | Creation timestamp |

Index: `idx_chunk_vector` (IVFFlat on embedding), `ix_resume_chunks_resume_id`.

## ORM

All models use SQLAlchemy 2.0 async style with `DeclarativeBase`:

```python
from app.core.database import Base

class ResumeReview(Base):
    __tablename__ = "resume_reviews"
    # ... columns
```

## Connection

```python
# Async engine + session factory with pgvector support
engine = create_async_engine(settings.DATABASE_URL, pool_size=10, max_overflow=20)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
```
