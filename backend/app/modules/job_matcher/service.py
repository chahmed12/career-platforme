import uuid
from typing import List

import httpx
import spacy
import numpy as np
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.db_models import JobMatchResult

nlp = spacy.load("en_core_web_lg")
ef = DefaultEmbeddingFunction()

TECH_KEYWORDS = [
    "Python", "React", "Docker", "FastAPI", "PostgreSQL",
    "Redis", "TypeScript", "Node.js", "AWS", "GCP", "Kubernetes",
    "JavaScript", "SQL", "MongoDB", "GraphQL", "REST", "Git",
    "CI/CD", "Machine Learning", "Deep Learning", "NLP",
    "TensorFlow", "PyTorch", "Java", "Go", "Rust", "C++",
]


def extract_skills(resume_text: str) -> List[str]:
    doc = nlp(resume_text)
    entities = []

    for ent in doc.ents:
        if ent.label_ in ["SKILL", "ORG", "PRODUCT"]:
            entities.append(ent.text)

    for kw in TECH_KEYWORDS:
        if kw.lower() in resume_text.lower():
            entities.append(kw)

    return list(set(entities))


async def search_jobs(skills: List[str], location: str = "") -> List[dict]:
    query = " ".join(skills[:3])
    url = "https://remotive.com/api/remote-jobs"
    params = {"search": query, "limit": 10}
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        jobs_data = resp.json().get("jobs", [])
    return jobs_data[:10]


def rank_jobs(resume_text: str, jobs: List[dict]) -> List[dict]:
    descriptions = [job.get("description", job.get("title", "")) for job in jobs]
    all_texts = [resume_text] + descriptions
    all_embeddings = ef(all_texts)
    resume_vec = np.array([all_embeddings[0]])
    job_vecs = np.array(all_embeddings[1:])
    scores = cosine_similarity(resume_vec, job_vecs)[0]
    ranked = [
        {**job, "similarity_score": round(float(scores[i]), 4)}
        for i, job in enumerate(jobs)
    ]
    return sorted(ranked, key=lambda x: x["similarity_score"], reverse=True)


class JobMatcherService:
    async def match_jobs(self, resume_text: str, location: str, db: AsyncSession) -> dict:
        skills = extract_skills(resume_text)
        jobs = await search_jobs(skills, location)
        ranked = rank_jobs(resume_text, jobs)

        session_id = str(uuid.uuid4())
        result = JobMatchResult(
            session_id=uuid.UUID(session_id),
            resume_text=resume_text,
            matched_jobs=ranked,
        )
        db.add(result)
        await db.commit()

        return {
            "session_id": session_id,
            "matched_jobs": ranked,
        }
