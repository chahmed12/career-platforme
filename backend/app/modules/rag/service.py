import asyncio
import json
import re
import uuid
from typing import List

import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.db_models import ResumeReview


def _extract_json(text: str) -> str:
    match = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
    return match.group(1).strip() if match else text.strip()


def extract_text_from_pdf(file_bytes: bytes) -> str:
    import fitz
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text


class RAGService:
    def __init__(self):
        self.chroma_client = chromadb.Client()
        self.ef = embedding_functions.DefaultEmbeddingFunction()
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        self.llm = ChatGroq(model="llama-3.1-8b-instant", groq_api_key=settings.GROQ_API_KEY)

    async def review_resume(self, file_bytes: bytes, filename: str, job_role: str, db: AsyncSession) -> dict:
        resume_text = await asyncio.to_thread(extract_text_from_pdf, file_bytes)

        chunks = self.splitter.split_text(resume_text)

        session_id = str(uuid.uuid4())
        collection = self.chroma_client.create_collection(
            name=f"resume_{session_id}",
            embedding_function=self.ef
        )
        collection.add(
            documents=chunks,
            ids=[f"{session_id}_chunk_{i}" for i in range(len(chunks))]
        )

        results = collection.query(query_texts=[job_role], n_results=5)
        context = "\n\n".join(results["documents"][0])

        system_prompt = """You are an expert ATS specialist and career coach.
Analyze the provided resume context against the target job role.
Return ONLY a valid JSON object with this exact structure:
{
  "overall_score": <int 0-100>,
  "ats_score": <int 0-100>,
  "strengths": [<string>, ...],
  "weaknesses": [<string>, ...],
  "gaps": [<string>, ...],
  "improvement_suggestions": [<string>, ...]
}
No preamble, no markdown, only the JSON object."""

        human_prompt = f"""Target Job Role: {job_role}

Resume Context:
{context}

Evaluate this resume against the job role and return the JSON evaluation."""

        response = await asyncio.to_thread(self.llm.invoke, [SystemMessage(content=system_prompt), HumanMessage(content=human_prompt)])
        try:
            evaluation = json.loads(_extract_json(response.content))
        except json.JSONDecodeError:
            evaluation = {
                "overall_score": 0,
                "ats_score": 0,
                "strengths": [],
                "weaknesses": [],
                "gaps": [],
                "improvement_suggestions": [],
            }

        review = ResumeReview(
            session_id=uuid.UUID(session_id),
            filename=filename,
            job_role=job_role,
            overall_score=evaluation["overall_score"],
            ats_score=evaluation["ats_score"],
            strengths=evaluation["strengths"],
            weaknesses=evaluation["weaknesses"],
            gaps=evaluation["gaps"],
            improvement_suggestions=evaluation["improvement_suggestions"],
        )
        db.add(review)
        await db.commit()

        self.chroma_client.delete_collection(f"resume_{session_id}")

        return {
            "session_id": session_id,
            "overall_score": evaluation["overall_score"],
            "ats_score": evaluation["ats_score"],
            "strengths": evaluation["strengths"],
            "weaknesses": evaluation["weaknesses"],
            "gaps": evaluation["gaps"],
            "improvement_suggestions": evaluation["improvement_suggestions"],
        }
