from pydantic import BaseModel
from typing import List, Optional
import uuid


class JobMatcherRequest(BaseModel):
    resume_text: str
    location: Optional[str] = ""


class JobMatcherResponse(BaseModel):
    session_id: str
    matched_jobs: List[dict]
