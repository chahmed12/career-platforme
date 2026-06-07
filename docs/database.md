# Database Schema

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
| `created_at` | DATETIME | Creation timestamp |

### interview_sessions

Stores active and completed interview sessions.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID (PK) | Primary key |
| `user_id` | VARCHAR(255) | User identifier |
| `job_role` | VARCHAR(255) | Job role being interviewed for |
| `conversation_history` | JSON | Array of `{role, content}` messages |
| `scores` | JSON | Cumulative scores per competency |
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
# Async engine + session factory
engine = create_async_engine(settings.DATABASE_URL)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession)
```
