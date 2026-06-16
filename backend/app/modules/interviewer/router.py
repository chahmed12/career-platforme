from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.interviewer.service import InterviewerService
from app.modules.interviewer.schemas import (
    InterviewStartRequest,
    InterviewStartResponse,
    InterviewSubmitRequest,
    InterviewSubmitResponse,
    InterviewFinalizeResponse,
)

router = APIRouter(prefix="/api/interviewer", tags=["AI Interviewer"])
interviewer_service = InterviewerService()


@router.post("/start", response_model=InterviewStartResponse)
async def start_interview(
    req: InterviewStartRequest,
    db: AsyncSession = Depends(get_session),
):
    result = await interviewer_service.start_session(req.user_id, req.job_role, req.num_questions, db)
    return result


@router.post("/submit", response_model=InterviewSubmitResponse)
async def submit_answer(
    req: InterviewSubmitRequest,
    db: AsyncSession = Depends(get_session),
):
    try:
        result = await interviewer_service.submit_answer(req.session_id, req.answer_text, db)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/finalize/{session_id}", response_model=InterviewFinalizeResponse)
async def finalize_interview(
    session_id: str = Path(...),
    db: AsyncSession = Depends(get_session),
):
    try:
        result = await interviewer_service.finalize_session(session_id, db)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
