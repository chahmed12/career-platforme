from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class GapAnalysisItem(BaseModel):
    skill: str
    importance: str = Field(description="critical|important|nice_to_have")
    current_proficiency: str
    learning_resources: List[str] = []
    estimated_time: str = ""
    alternative_skills: List[str] = []


class SkillAnalysis(BaseModel):
    gap_analysis: List[GapAnalysisItem] = []
    overall_readiness: str = "unknown"
    recommended_focus: str = ""
    learning_path_summary: str = ""


class ResumeReviewResponse(BaseModel):
    session_id: str
    overall_score: int = Field(ge=0, le=100)
    ats_score: int = Field(ge=0, le=100)
    strengths: List[str] = []
    weaknesses: List[str] = []
    gaps: List[str] = []
    improvement_suggestions: List[str] = []
    skill_analysis: Optional[SkillAnalysis] = None
    processed_in_ms: Optional[int] = None
    warnings: Optional[List[str]] = None
