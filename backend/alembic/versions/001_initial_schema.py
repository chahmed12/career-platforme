"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-06-16 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    op.create_table(
        "job_match_results",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("resume_text", sa.Text(), nullable=False),
        sa.Column("matched_jobs", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "skill_nodes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("category", sa.String(100), nullable=True),
        sa.Column("aliases", sa.JSON(), nullable=True, server_default=sa.text("'[]'::json")),
        sa.Column("embedding", sa.ARRAY(sa.Float()), nullable=True),
        sa.Column("metadata", sa.JSON(), nullable=True, server_default=sa.text("'{}'::json")),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("name", name="uq_skill_node_name"),
    )
    op.create_index("ix_skill_nodes_name", "skill_nodes", ["name"])
    op.execute("CREATE INDEX IF NOT EXISTS ix_skill_nodes_name_trgm ON skill_nodes USING gin (name gin_trgm_ops)")

    op.create_table(
        "interview_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.String(255), nullable=False),
        sa.Column("job_role", sa.String(255), nullable=False),
        sa.Column("num_questions", sa.Integer(), nullable=True, server_default="5"),
        sa.Column("conversation_history", sa.JSON(), nullable=True),
        sa.Column("scores", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(20), nullable=True, server_default="active"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_interview_sessions_user_id", "interview_sessions", ["user_id"])

    op.create_table(
        "resume_reviews",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=False, unique=True),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("job_role", sa.String(255), nullable=False),
        sa.Column("overall_score", sa.Integer(), nullable=True),
        sa.Column("ats_score", sa.Integer(), nullable=True),
        sa.Column("strengths", sa.JSON(), nullable=True),
        sa.Column("weaknesses", sa.JSON(), nullable=True),
        sa.Column("gaps", sa.JSON(), nullable=True),
        sa.Column("improvement_suggestions", sa.JSON(), nullable=True),
        sa.Column("raw_text", sa.Text(), nullable=True),
        sa.Column("embedding", sa.ARRAY(sa.Float()), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "resume_skills",
        sa.Column("resume_review_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("resume_reviews.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("skill_node_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("skill_nodes.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("relevance_score", sa.Float(), nullable=True, server_default="0.5"),
        sa.Column("context", sa.Text(), nullable=True),
    )

    op.create_table(
        "skill_edges",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("source_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("skill_nodes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("skill_nodes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("relation_type", sa.String(50), nullable=False),
        sa.Column("weight", sa.Float(), nullable=True, server_default="1.0"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("source_id", "target_id", "relation_type", name="uq_skill_edge"),
    )
    op.create_index("ix_skill_edges_source_id", "skill_edges", ["source_id"])
    op.create_index("ix_skill_edges_target_id", "skill_edges", ["target_id"])

    op.create_table(
        "resume_chunks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("resume_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("resume_reviews.id", ondelete="CASCADE"), nullable=False),
        sa.Column("section_type", sa.String(50), nullable=True),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", sa.ARRAY(sa.Float()), nullable=True),
        sa.Column("metadata", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_resume_chunks_resume_id", "resume_chunks", ["resume_id"])
    op.create_index("idx_chunk_vector", "resume_chunks", ["embedding"], postgresql_using="ivfflat", postgresql_with={"lists": 100})


def downgrade() -> None:
    op.drop_table("resume_chunks")
    op.drop_table("skill_edges")
    op.drop_table("resume_skills")
    op.drop_table("resume_reviews")
    op.drop_table("interview_sessions")
    op.drop_table("skill_nodes")
    op.drop_table("job_match_results")
