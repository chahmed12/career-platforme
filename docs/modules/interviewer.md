# Module: AI Interviewer

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/interviewer/start` | Start a new interview session |
| POST | `/api/interviewer/submit` | Submit an answer and get next question |
| POST | `/api/interviewer/finalize` | Finalize session and generate report |

## Session Flow

### 1. Start Interview

**Request:**
```json
{
  "user_id": "user123",
  "job_role": "Software Engineer",
  "num_questions": 5
}
```

**Response:**
```json
{
  "session_id": "uuid-string",
  "question_text": "Tell me about a challenging project you worked on.",
  "audio_url": null
}
```

The system creates a new `InterviewSession` in PostgreSQL, then asks Groq to generate the first question.

### 2. Submit Answer

**Request:**
```json
{
  "session_id": "uuid-string",
  "answer_text": "I worked on a microservices migration..."
}
```

**Response:**
```json
{
  "next_question": "How did you handle service discovery?",
  "audio_url": null,
  "score": {
    "technical": 85,
    "communication": 75,
    "problem_solving": 80,
    "enthusiasm": 70
  },
  "feedback": "Good technical depth, improve structure",
  "is_final": false
}
```

The system:
1. Appends answer to conversation history
2. Sends full history + system prompt to Groq
3. Parses JSON response with scores, feedback, and next question
4. Updates session in database

### 3. Finalize

**Request:**
```
POST /api/interviewer/finalize?session_id=uuid-string
```

**Response:**
```json
{
  "overall_score": 77.5,
  "competency_scores": {
    "technical": 80,
    "communication": 75,
    "problem_solving": 78,
    "enthusiasm": 77
  },
  "narrative": "The candidate demonstrated strong technical knowledge...",
  "suggestions": ["Work on structuring answers using STAR method"]
}
```

## Scoring Rubric

Groq evaluates each answer on 4 dimensions (0-100):

| Competency | Description |
|------------|-------------|
| `technical` | Depth of technical knowledge |
| `communication` | Clarity and structure of answers |
| `problem_solving` | Analytical approach |
| `enthusiasm` | Passion and engagement |

## Implementation Notes

- All LLM calls are wrapped in `asyncio.to_thread` to avoid blocking the event loop.
- Session state (conversation history, cumulative scores) is persisted in PostgreSQL.
- The system prompt instructs Groq to track question count internally.
- If Groq returns malformed JSON, sensible defaults are used to prevent crashes.
