from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.job_matcher.service import JobMatcherService
from app.modules.job_matcher.schemas import JobMatcherRequest, JobMatcherResponse

router = APIRouter(prefix="/api/job-matcher", tags=["Job Matcher"])
job_matcher_service = JobMatcherService()


@router.post("/match", response_model=JobMatcherResponse)
async def match_jobs(
    req: JobMatcherRequest,
    db: AsyncSession = Depends(get_session),
):
    result = await job_matcher_service.match_jobs(req.resume_text, req.location, db)
    return result
