from pydantic import BaseModel
from typing import List, Optional, Dict
import uuid


class InterviewStartRequest(BaseModel):
    user_id: str
    job_role: str
    num_questions: int = 5


class InterviewStartResponse(BaseModel):
    session_id: str
    question_text: str
    audio_url: Optional[str] = None


class InterviewSubmitRequest(BaseModel):
    session_id: str
    answer_text: Optional[str] = None


class InterviewSubmitResponse(BaseModel):
    next_question: Optional[str]
    audio_url: Optional[str] = None
    score: Optional[Dict[str, int]] = None
    feedback: Optional[str] = None
    is_final: bool = False


class InterviewFinalizeResponse(BaseModel):
    overall_score: float
    competency_scores: Dict[str, int]
    narrative: str
    suggestions: List[str]
