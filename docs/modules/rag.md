# Module: AI Resume Reviewer (RAG)

## Endpoint

**`POST /api/resume/review`**

## Description

Analyzes a resume (PDF or TXT) against a target job role using Retrieval-Augmented Generation (RAG). The system extracts text, chunks it, embeds it into ChromaDB, retrieves the most relevant chunks for the job role, and generates a structured evaluation via Groq LLM.

## Request

- `file`: PDF or TXT file (multipart/form-data)
- `job_role`: Target job role string (form field)

## Response

```json
{
  "session_id": "uuid-string",
  "overall_score": 78,
  "ats_score": 65,
  "strengths": ["Strong technical background", "Relevant project experience"],
  "weaknesses": ["Missing leadership examples", "Weak action verbs"],
  "gaps": ["No cloud computing experience mentioned"],
  "improvement_suggestions": ["Add quantifiable achievements", "Include AWS/cloud skills"]
}
```

## Pipeline

```
PDF Upload -> Text Extraction (PyMuPDF)
    -> Chunking (RecursiveCharacterTextSplitter, 1000 chars, 100 overlap)
    -> Embedding (ChromaDB DefaultEmbeddingFunction, ONNX all-MiniLM-L6-v2)
    -> Chunk Storage in ChromaDB -> Query (top-5 chunks by job role similarity)
    -> Groq LLM (llama-3.1-8b-instant) -> JSON Evaluation
    -> Persist to PostgreSQL -> Cleanup ChromaDB collection
```

## Implementation Details

- **Text Extraction**: Uses PyMuPDF (`fitz`) for PDF parsing. Fallback to raw text for `.txt` files.
- **Chunking**: LangChain `RecursiveCharacterTextSplitter` with `chunk_size=1000`, `chunk_overlap=100`.
- **Embeddings**: ChromaDB `DefaultEmbeddingFunction()` (ONNX runtime, all-MiniLM-L6-v2) — no PyTorch/CUDA needed.
- **Vector Store**: ChromaDB with session-scoped collection named `resume_{session_id}`. Collection is deleted after response.
- **LLM**: `ChatGroq` with `llama-3.1-8b-instant`. System prompt enforces strict JSON output.
- **JSON Extraction**: LLM responses may wrap JSON in markdown code blocks; `_extract_json()` strips them before `json.loads()`.
- **Database**: Result persisted in `resume_reviews` table.
