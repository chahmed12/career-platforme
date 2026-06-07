# Module: Semantic Job Matcher

## Endpoint

**`POST /api/job-matcher/match`**

## Description

Extracts skills from a resume using spaCy NER, searches for matching remote jobs via Remotive API, and ranks results by semantic similarity using sentence-transformers.

## Request

```json
{
  "resume_text": "Experienced Python developer with React and Docker...",
  "location": ""
}
```

## Response

```json
{
  "session_id": "uuid-string",
  "matched_jobs": [
    {
      "title": "Senior Python Developer",
      "company_name": "Tech Corp",
      "candidate_required_location": "Worldwide",
      "description": "We are looking for...",
      "url": "https://remotive.com/...",
      "similarity_score": 0.8765
    }
  ]
}
```

## Pipeline

```
Resume Text -> spaCy NER (SKILL, ORG, PRODUCT entities)
    -> Rule-based keyword matching (30+ tech keywords)
    -> Remotive API search (top-50 results, 100% gratuit)
    -> ChromaDB DefaultEmbeddingFunction (ONNX, all-MiniLM-L6-v2)
    -> Cosine similarity ranking (scikit-learn)
    -> Persist to PostgreSQL
```

## Skill Extraction

Two-phase approach:
1. **NER**: Standard spaCy entity recognition for `SKILL`, `ORG`, `PRODUCT` labels
2. **Keyword matching**: 30+ predefined tech keywords matched case-insensitively

## Similarity Scoring

Uses ChromaDB `DefaultEmbeddingFunction()` (ONNX runtime, all-MiniLM-L6-v2) to embed both the resume and each job description, then computes cosine similarity via scikit-learn. Results are sorted descending by similarity score. No PyTorch required — the ONNX model is downloaded at first call (~80 MB).
