import asyncio
import logging
import time
import uuid

import fitz
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import ResumeReview, ResumeChunk
from app.core.config import get_settings
from app.core.database import init_db

from app.rag.chunking import chunk_resume, format_chunks_for_llm, Chunk
from app.rag.hybrid_search import hybrid_search
from app.rag.embedding import embed_texts

from app.graph.entity_extractor import EntityExtractor
from app.graph.graph_service import (
    find_gaps_for_role,
    enrich_skill_graph_from_job_role,
    link_resume_to_skills,
)

from app.agents.base import AgentContext
from app.agents.orchestrator import orchestrate_review

logger = logging.getLogger("career.service.rag")


class RAGService:
    def __init__(self):
        self.entity_extractor = EntityExtractor()

    async def initialize(self):
        try:
            await init_db()
        except Exception as e:
            logger.warning("Database init (expected on first run): %s", e)

    async def review_resume(
        self,
        file_bytes: bytes,
        filename: str,
        job_role: str,
        db: AsyncSession,
    ) -> dict:
        start_time = time.monotonic()
        session_id = str(uuid.uuid4())

        resume_text = await asyncio.to_thread(self._extract_pdf_text, file_bytes)
        if not resume_text.strip():
            return {
                "session_id": session_id,
                "overall_score": 0,
                "ats_score": 0,
                "strengths": [],
                "weaknesses": ["Could not extract text from PDF"],
                "gaps": [],
                "improvement_suggestions": ["Ensure the PDF contains selectable text"],
                "skill_analysis": None,
                "processed_in_ms": 0,
            }

        chunks = chunk_resume(
            resume_text,
            chunk_size=get_settings().CHUNK_SIZE,
            chunk_overlap=get_settings().CHUNK_OVERLAP,
        )

        entities = await self.entity_extractor.extract_from_text(resume_text)
        logger.info(
            "Extracted %d tech skills, %d soft skills, %d domains for %s",
            len(entities.technical_skills),
            len(entities.soft_skills),
            len(entities.domains),
            filename,
        )

        hybrid_results = await hybrid_search(
            query=job_role,
            chunks=chunks,
            top_k=get_settings().TOP_K_RETRIEVAL,
            alpha=get_settings().HYBRID_SEARCH_ALPHA,
        )
        context_for_llm = format_chunks_for_llm([r for r in hybrid_results])

        try:
            await enrich_skill_graph_from_job_role(db, job_role, entities.technical_skills)
        except Exception as e:
            logger.warning("Could not enrich skill graph: %s", e)

        graph_context = None
        try:
            graph_context = await find_gaps_for_role(db, None, job_role)
        except Exception as e:
            logger.warning("Graph gap analysis unavailable: %s", e)

        ctx = AgentContext(
            session_id=session_id,
            resume_text=resume_text,
            resume_filename=filename,
            job_role=job_role,
            entities=entities.to_dict(),
            chunks=chunks,
            hybrid_results=hybrid_results,
        )
        ctx.metadata["context_for_llm"] = context_for_llm
        ctx.metadata["graph_context"] = graph_context

        final_response = await orchestrate_review(ctx)

        review_record = ResumeReview(
            id=uuid.uuid4(),
            session_id=uuid.UUID(session_id),
            filename=filename,
            job_role=job_role,
            overall_score=final_response.get("overall_score", 0),
            ats_score=final_response.get("ats_score", 0),
            strengths=final_response.get("strengths", []),
            weaknesses=final_response.get("weaknesses", []),
            gaps=final_response.get("gaps", []),
            improvement_suggestions=final_response.get("improvement_suggestions", []),
            raw_text=resume_text[:5000],
        )
        db.add(review_record)
        await db.flush()

        warnings: list[str] = []

        try:
            await link_resume_to_skills(db, review_record.id, entities, job_role)
        except Exception as e:
            logger.warning("Failed to link skills: %s", e)
            warnings.append(f"skill_linking_failed: {e}")

        try:
            MAX_STORED_CHUNKS = 20
            if len(chunks) > MAX_STORED_CHUNKS:
                logger.warning("Truncating %d chunks to %d for storage", len(chunks), MAX_STORED_CHUNKS)
            chunk_texts = [c.content for c in chunks]
            chunk_embeddings = await embed_texts(chunk_texts[:MAX_STORED_CHUNKS])
            for i, chunk in enumerate(chunks[:MAX_STORED_CHUNKS]):
                embedding = chunk_embeddings[i] if i < len(chunk_embeddings) else None
                chunk_record = ResumeChunk(
                    resume_id=review_record.id,
                    section_type=chunk.section_type,
                    chunk_index=chunk.chunk_index,
                    content=chunk.content[:1000],
                    embedding=embedding,
                    chunk_metadata=chunk.metadata,
                )
                db.add(chunk_record)
        except Exception as e:
            logger.warning("Failed to store chunks: %s", e)
            warnings.append(f"chunk_storage_failed: {e}")

        await db.commit()

        processing_time = round((time.monotonic() - start_time) * 1000)

        final_response["skill_analysis"] = ctx.skill_analysis
        final_response["processed_in_ms"] = processing_time
        if warnings:
            final_response["warnings"] = warnings

        logger.info(
            "Review complete: session=%s score=%d time=%dms chunks=%d skills=%d",
            session_id,
            final_response.get("overall_score", 0),
            processing_time,
            len(chunks),
            len(entities.all_skills),
        )

        return final_response

    def _extract_pdf_text(self, file_bytes: bytes) -> str:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
