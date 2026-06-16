import uuid
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import SkillNode, SkillEdge, resume_skills
from app.graph.entity_extractor import ExtractedEntities

logger = logging.getLogger("career.graph")


@dataclass
class GraphContext:
    required_skills: List[str]
    present_skills: List[str]
    missing_skills: List[str]
    skill_relations: List[Dict[str, str]]
    recommended_learning_path: List[str]
    similar_roles: List[str]


RELATION_TYPES = {
    "requires": "REQUIRED_FOR",
    "alternative": "ALTERNATIVE_TO",
    "prerequisite": "PREREQUISITE_FOR",
    "enhances": "ENHANCES",
    "related": "RELATED_TO",
}


async def find_or_create_skill(db: AsyncSession, name: str, category: Optional[str] = None) -> SkillNode:
    result = await db.execute(
        select(SkillNode).where(SkillNode.name.ilike(name))
    )
    existing = result.scalar_one_or_none()
    if existing:
        return existing

    skill = SkillNode(
        id=uuid.uuid4(),
        name=name.strip(),
        category=category,
        metadata={},
    )
    db.add(skill)
    await db.flush()
    return skill


async def link_skills(
    db: AsyncSession,
    source_name: str,
    target_name: str,
    relation_type: str,
    weight: float = 1.0,
):
    source = await find_or_create_skill(db, source_name)
    target = await find_or_create_skill(db, target_name)

    existing = await db.execute(
        select(SkillEdge).where(
            SkillEdge.source_id == source.id,
            SkillEdge.target_id == target.id,
            SkillEdge.relation_type == relation_type,
        )
    )
    if existing.scalar_one_or_none():
        return

    edge = SkillEdge(
        source_id=source.id,
        target_id=target.id,
        relation_type=relation_type,
        weight=weight,
    )
    db.add(edge)
    await db.flush()


async def link_resume_to_skills(
    db: AsyncSession,
    resume_id: uuid.UUID,
    entities: ExtractedEntities,
    job_role: str,
):
    skill_objs = []
    for skill_name in entities.all_skills:
        skill = await find_or_create_skill(db, skill_name, category="technical")
        skill_objs.append(skill)

    role_skill = await find_or_create_skill(db, job_role, category="role")
    skill_objs.append(role_skill)

    for skill in skill_objs:
        existing = await db.execute(
            select(resume_skills).where(
                resume_skills.c.resume_review_id == resume_id,
                resume_skills.c.skill_node_id == skill.id,
            )
        )
        if not existing.fetchone():
            await db.execute(
                resume_skills.insert().values(
                    resume_review_id=resume_id,
                    skill_node_id=skill.id,
                    relevance_score=1.0,
                )
            )

    for i, skill_a in enumerate(skill_objs[:-1]):
        for skill_b in skill_objs[i + 1:]:
            if skill_a.id != skill_b.id:
                await link_skills(db, skill_a.name, skill_b.name, "related", weight=0.5)


async def find_gaps_for_role(
    db: AsyncSession,
    resume_id: Optional[uuid.UUID],
    job_role: str,
    max_hops: int = 2,
) -> GraphContext:
    role_node = await db.execute(
        select(SkillNode).where(SkillNode.name.ilike(job_role))
    )
    role = role_node.scalar_one_or_none()
    if not role:
        return GraphContext(
            required_skills=[],
            present_skills=[],
            missing_skills=[],
            skill_relations=[],
            recommended_learning_path=[],
            similar_roles=[],
        )

    present_skills: List[str] = []
    if resume_id is not None:
        present_result = await db.execute(
            text("""
                SELECT sn.name FROM skill_nodes sn
                JOIN resume_skills rs ON rs.skill_node_id = sn.id
                WHERE rs.resume_review_id = :resume_id
            """),
            {"resume_id": resume_id},
        )
        present_skills = [row[0] for row in present_result.fetchall()]

    required_result = await db.execute(
        text(f"""
            WITH RECURSIVE required_skills AS (
                SELECT source_id, target_id, 0 AS depth
                FROM skill_edges
                WHERE target_id = :role_id
                UNION
                SELECT e.source_id, e.target_id, r.depth + 1
                FROM skill_edges e
                JOIN required_skills r ON e.target_id = r.source_id
                WHERE r.depth < :max_hops
            )
            SELECT DISTINCT sn.name, rs2.relation_type
            FROM required_skills rs
            JOIN skill_nodes sn ON sn.id = rs.source_id
            JOIN skill_edges rs2 ON rs2.source_id = rs.source_id AND rs2.target_id = rs.target_id
        """),
        {"role_id": role.id, "max_hops": max_hops},
    )
    required_rows = required_result.fetchall()
    required_skills = list(set(row[0] for row in required_rows))

    present_set = set(s.lower() for s in present_skills)
    missing_skills = [s for s in required_skills if s.lower() not in present_set]

    prereq_result = await db.execute(
        text(f"""
            WITH RECURSIVE learning_path AS (
                SELECT source_id, target_id, 0 AS depth
                FROM skill_edges
                WHERE relation_type = 'PREREQUISITE_FOR'
                AND target_id = :role_id
                UNION
                SELECT e.source_id, e.target_id, lp.depth + 1
                FROM skill_edges e
                JOIN learning_path lp ON e.target_id = lp.source_id
                WHERE lp.depth < :max_hops
            )
            SELECT DISTINCT sn.name, lp.depth
            FROM learning_path lp
            JOIN skill_nodes sn ON sn.id = lp.source_id
            ORDER BY lp.depth ASC
        """),
        {"role_id": role.id, "max_hops": max_hops},
    )
    learning_result = prereq_result.fetchall()
    learning_path = [row[0] for row in learning_result]

    similar_result = await db.execute(
        text("""
            SELECT DISTINCT sn.name
            FROM skill_edges e
            JOIN skill_nodes sn ON sn.id = e.target_id
            WHERE e.source_id = :role_id AND e.relation_type = 'RELATED_TO'
            LIMIT 5
        """),
        {"role_id": role.id},
    )
    similar_roles = [row[0] for row in similar_result.fetchall()]

    relations = []
    for row in required_rows:
        relations.append({"source": row[0], "type": row[1]})

    return GraphContext(
        required_skills=required_skills,
        present_skills=present_skills,
        missing_skills=missing_skills,
        skill_relations=relations,
        recommended_learning_path=learning_path,
        similar_roles=similar_roles,
    )


async def enrich_skill_graph_from_job_role(db: AsyncSession, job_role: str, job_skills: List[str]):
    role_node = await find_or_create_skill(db, job_role, category="role")
    for skill_name in job_skills:
        skill_node = await find_or_create_skill(db, skill_name, category="technical")
        existing = await db.execute(
            select(SkillEdge).where(
                SkillEdge.source_id == skill_node.id,
                SkillEdge.target_id == role_node.id,
                SkillEdge.relation_type == "REQUIRED_FOR",
            )
        )
        if not existing.scalar_one_or_none():
            edge = SkillEdge(
                source_id=skill_node.id,
                target_id=role_node.id,
                relation_type="REQUIRED_FOR",
                weight=1.0,
            )
            db.add(edge)
