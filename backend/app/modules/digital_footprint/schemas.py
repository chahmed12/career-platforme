from pydantic import BaseModel
from typing import List, Optional


class FootprintRequest(BaseModel):
    username: str


class FootprintResponse(BaseModel):
    professional_summary: str
    technical_strengths: List[str]
    top_languages: List[str]
    profile_improvements: List[str]
