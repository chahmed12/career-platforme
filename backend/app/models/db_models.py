import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, Text, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class ResumeReview(Base):
    __tablename__ = "resume_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), unique=True, nullable=False, default=uuid.uuid4)
    filename = Column(String(255), nullable=False)
    job_role = Column(String(255), nullable=False)
    overall_score = Column(Integer, nullable=True)
    ats_score = Column(Integer, nullable=True)
    strengths = Column(JSON, nullable=True)
    weaknesses = Column(JSON, nullable=True)
    gaps = Column(JSON, nullable=True)
    improvement_suggestions = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(255), nullable=False)
    job_role = Column(String(255), nullable=False)
    conversation_history = Column(JSON, nullable=True, default=list)
    scores = Column(JSON, nullable=True, default=dict)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)


class JobMatchResult(Base):
    __tablename__ = "job_match_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), nullable=False, default=uuid.uuid4)
    resume_text = Column(Text, nullable=False)
    matched_jobs = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
