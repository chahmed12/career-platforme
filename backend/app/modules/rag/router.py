import logging

from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.rag.service import RAGService
from app.modules.rag.schemas import ResumeReviewResponse

logger = logging.getLogger("career.api.resume")

router = APIRouter(prefix="/api/resume", tags=["Resume Review"])
rag_service = RAGService()

MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {"application/pdf"}


@router.post("/review", response_model=ResumeReviewResponse)
async def review_resume(
    file: UploadFile = File(...),
    job_role: str = Form(...),
    db: AsyncSession = Depends(get_session),
):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type: {file.content_type}. Only PDF is accepted.",
        )

    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum is {MAX_FILE_SIZE // (1024*1024)}MB.",
        )

    if not job_role.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="job_role is required and must not be empty.",
        )

    if len(job_role) > 255:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="job_role must be 255 characters or fewer.",
        )

    result = await rag_service.review_resume(file_bytes, file.filename, job_role.strip(), db)

    return result
