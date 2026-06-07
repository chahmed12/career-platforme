from pydantic import BaseModel
from typing import List, Optional
import uuid


class ResumeReviewRequest(BaseModel):
    job_role: str


class ResumeReviewResponse(BaseModel):
    session_id: str
    overall_score: int
    ats_score: int
    strengths: List[str]
    weaknesses: List[str]
    gaps: List[str]
    improvement_suggestions: List[str]
