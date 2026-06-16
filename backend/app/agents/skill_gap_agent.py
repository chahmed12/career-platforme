import asyncio
import json
import re
import time
import logging
from typing import Optional

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.base import AgentContext, AgentResult, AgentStatus
from app.core.config import get_settings
from app.graph.graph_service import GraphContext

logger = logging.getLogger("career.agent.skill_gap")

SYSTEM_PROMPT = """You are a senior technical skills analyst and learning path advisor.

You analyze skill gaps between a candidate's current skills and the requirements of a target job role.

Given:
1. The candidate's current skills (extracted from their resume)
2. The skills REQUIRED for the target role (from our knowledge graph)
3. The MISSING skills (gaps)
4. The learning path to fill those gaps

Your job:
- Prioritize gaps by impact (which missing skills matter most?)
- Suggest concrete, actionable learning resources
- Estimate time to close each gap
- Identify alternative skills that could substitute

Return ONLY valid JSON:
{
  "gap_analysis": [
    {
      "skill": "skill_name",
      "importance": "critical|important|nice_to_have",
      "current_proficiency": "none|beginner",
      "learning_resources": ["resource1", "resource2"],
      "estimated_time": "X weeks",
      "alternative_skills": ["alt1", "alt2"]
    }
  ],
  "overall_readiness": "low|medium|high",
  "recommended_focus": "2-3 sentence recommendation",
  "learning_path_summary": "Step-by-step plan overview"
}"""


async def run_skill_gap_agent(ctx: AgentContext) -> AgentResult:
    logger.info("SkillGapAgent: analyzing gaps for role=%s", ctx.job_role)
    start_time = time.monotonic()

    try:
        graph_ctx: Optional[GraphContext] = ctx.metadata.get("graph_context")
        if not graph_ctx or not graph_ctx.missing_skills:
            logger.info("SkillGapAgent: no graph context or no gaps found")
            return AgentResult(
                status=AgentStatus.SKIPPED,
                duration_ms=(time.monotonic() - start_time) * 1000,
                output={
                    "gap_analysis": [],
                    "overall_readiness": "unknown",
                    "recommended_focus": "Unable to perform skill gap analysis — knowledge graph not yet populated.",
                    "learning_path_summary": "",
                },
                metadata={"reason": "no_graph_data"},
            )

        missing_skills_str = ", ".join(graph_ctx.missing_skills)
        present_skills_str = ", ".join(graph_ctx.present_skills)
        learning_path_str = " → ".join(graph_ctx.recommended_learning_path) if graph_ctx.recommended_learning_path else "Not available"

        llm = ChatGroq(
            model=get_settings().LLM_MODEL,
            groq_api_key=get_settings().GROQ_API_KEY,
            temperature=0.2,
            max_tokens=get_settings().LLM_MAX_TOKENS,
        )

        prompt = f"""Target Role: {ctx.job_role}

Current Skills: {present_skills_str or "None extracted"}

Missing Skills (gaps): {missing_skills_str or "None identified"}

Recommended Learning Path: {learning_path_str}

Analyze these gaps and provide prioritized recommendations."""

        response = await asyncio.wait_for(
            asyncio.to_thread(
                llm.invoke,
                [
                    SystemMessage(content=SYSTEM_PROMPT),
                    HumanMessage(content=prompt),
                ],
            ),
            timeout=get_settings().LLM_TIMEOUT,
        )

        try:
            match = re.search(r'```(?:json)?\s*([\s\S]*?)```', response.content)
            json_str = match.group(1).strip() if match else response.content.strip()
            result = json.loads(json_str)
        except (json.JSONDecodeError, AttributeError):
            logger.warning("SkillGapAgent: JSON parse failed, using template")
            result = {
                "gap_analysis": [
                    {
                        "skill": s,
                        "importance": "critical",
                        "current_proficiency": "none",
                        "learning_resources": [],
                        "estimated_time": "Varies",
                        "alternative_skills": [],
                    }
                    for s in graph_ctx.missing_skills
                ],
                "overall_readiness": "low" if len(graph_ctx.missing_skills) > 3 else "medium",
                "recommended_focus": f"Focus on acquiring: {missing_skills_str}",
                "learning_path_summary": learning_path_str,
            }

        elapsed = (time.monotonic() - start_time) * 1000
        return AgentResult(
            status=AgentStatus.SUCCESS,
            output=result,
            duration_ms=elapsed,
        )

    except Exception as e:
        elapsed = (time.monotonic() - start_time) * 1000
        logger.error("SkillGapAgent: failed: %s", e, exc_info=True)
        return AgentResult(
            status=AgentStatus.FAILED,
            output={
                "gap_analysis": [],
                "overall_readiness": "unknown",
                "recommended_focus": f"Analysis interrupted: {str(e)}",
                "learning_path_summary": "",
            },
            error=str(e),
            duration_ms=elapsed,
        )
