from fastapi import APIRouter, UploadFile, File, Form, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.rag.service import RAGService
from app.modules.rag.schemas import ResumeReviewResponse

router = APIRouter(prefix="/api/resume", tags=["Resume Review"])
rag_service = RAGService()


@router.post("/review", response_model=ResumeReviewResponse)
async def review_resume(
    file: UploadFile = File(...),
    job_role: str = Form(...),
    db: AsyncSession = Depends(get_session),
):
    file_bytes = await file.read()
    result = await rag_service.review_resume(file_bytes, file.filename, job_role, db)
    return result
