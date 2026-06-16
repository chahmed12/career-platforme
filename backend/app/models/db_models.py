import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Integer, Text, DateTime, JSON, Float, ForeignKey, Table, UniqueConstraint, Index
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


resume_skills = Table(
    "resume_skills", Base.metadata,
    Column("resume_review_id", UUID(as_uuid=True), ForeignKey("resume_reviews.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_node_id", UUID(as_uuid=True), ForeignKey("skill_nodes.id", ondelete="CASCADE"), primary_key=True),
    Column("relevance_score", Float, default=0.5),
    Column("context", Text, nullable=True),
)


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
    raw_text = Column(Text, nullable=True)
    embedding = Column(Vector(384), nullable=True)
    created_at = Column(DateTime, default=_utcnow)

    skills = relationship("SkillNode", secondary=resume_skills, back_populates="resumes")


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(255), nullable=False, index=True)
    job_role = Column(String(255), nullable=False)
    num_questions = Column(Integer, default=5)
    conversation_history = Column(JSON, nullable=True, default=list)
    scores = Column(JSON, nullable=True, default=dict)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=_utcnow)


class JobMatchResult(Base):
    __tablename__ = "job_match_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), nullable=False, default=uuid.uuid4)
    resume_text = Column(Text, nullable=False)
    matched_jobs = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=_utcnow)


class SkillNode(Base):
    __tablename__ = "skill_nodes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True, index=True)
    category = Column(String(100), nullable=True)
    aliases = Column(JSON, nullable=True, default=list)
    embedding = Column(Vector(384), nullable=True)
    node_metadata = Column("metadata", JSON, nullable=True, default=dict)
    created_at = Column(DateTime, default=_utcnow)

    resumes = relationship("ResumeReview", secondary=resume_skills, back_populates="skills")
    outgoing_edges = relationship(
        "SkillEdge",
        foreign_keys="SkillEdge.source_id",
        back_populates="source",
        lazy="selectin",
    )
    incoming_edges = relationship(
        "SkillEdge",
        foreign_keys="SkillEdge.target_id",
        back_populates="target",
        lazy="selectin",
    )


class SkillEdge(Base):
    __tablename__ = "skill_edges"
    __table_args__ = (
        UniqueConstraint("source_id", "target_id", "relation_type", name="uq_skill_edge"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id = Column(UUID(as_uuid=True), ForeignKey("skill_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    target_id = Column(UUID(as_uuid=True), ForeignKey("skill_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    relation_type = Column(String(50), nullable=False)
    weight = Column(Float, default=1.0)
    created_at = Column(DateTime, default=_utcnow)

    source = relationship("SkillNode", foreign_keys=[source_id], back_populates="outgoing_edges")
    target = relationship("SkillNode", foreign_keys=[target_id], back_populates="incoming_edges")


class ResumeChunk(Base):
    __tablename__ = "resume_chunks"
    __table_args__ = (
        Index("idx_chunk_vector", "embedding", postgresql_using="ivfflat", postgresql_with={"lists": 100}),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resume_id = Column(UUID(as_uuid=True), ForeignKey("resume_reviews.id", ondelete="CASCADE"), nullable=False, index=True)
    section_type = Column(String(50), nullable=True)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(384), nullable=True)
    chunk_metadata = Column("metadata", JSON, nullable=True, default=dict)
    created_at = Column(DateTime, default=_utcnow)
