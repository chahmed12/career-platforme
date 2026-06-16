import logging
import time
from typing import Dict, Any, List

from app.agents.base import AgentContext, AgentResult, AgentStatus
from app.agents.resume_analyst_agent import run_resume_analyst
from app.agents.skill_gap_agent import run_skill_gap_agent

logger = logging.getLogger("career.orchestrator")


async def orchestrate_review(
    ctx: AgentContext,
) -> Dict[str, Any]:
    start_time = time.monotonic()
    logger.info("Orchestrator: starting review session=%s role=%s", ctx.session_id, ctx.job_role)

    ctx.trace.append({"agent": "orchestrator", "phase": "plan", "status": "started"})

    agent_results: List[Dict[str, Any]] = []

    resume_result = await run_resume_analyst(ctx)
    agent_results.append({
        "agent": "resume_analyst",
        "status": resume_result.status.value,
        "duration_ms": resume_result.duration_ms,
    })

    if resume_result.status == AgentStatus.SUCCESS:
        ctx.evaluation = resume_result.output
        ctx.trace.append({
            "agent": "resume_analyst",
            "phase": "execute",
            "status": "success",
            "overall_score": resume_result.output.get("overall_score"),
        })
    else:
        ctx.errors.append(f"ResumeAnalyst: {resume_result.error}")
        ctx.evaluation = resume_result.output or _empty_evaluation()

    skill_result = await run_skill_gap_agent(ctx)
    agent_results.append({
        "agent": "skill_gap",
        "status": skill_result.status.value,
        "duration_ms": skill_result.duration_ms,
    })

    if skill_result.status == AgentStatus.SUCCESS:
        ctx.skill_analysis = skill_result.output
        ctx.trace.append({
            "agent": "skill_gap",
            "phase": "execute",
            "status": "success",
        })
    elif skill_result.status == AgentStatus.SKIPPED:
        ctx.trace.append({
            "agent": "skill_gap",
            "phase": "execute",
            "status": "skipped",
            "reason": skill_result.metadata.get("reason", "no data"),
        })
    else:
        ctx.errors.append(f"SkillGap: {skill_result.error}")
        ctx.skill_analysis = skill_result.output

    evaluation = ctx.evaluation or _empty_evaluation()

    final_response = {
        "session_id": ctx.session_id,
        "overall_score": evaluation.get("overall_score", 0),
        "ats_score": evaluation.get("ats_score", 0),
        "strengths": evaluation.get("strengths", []),
        "weaknesses": evaluation.get("weaknesses", []),
        "gaps": evaluation.get("gaps", []),
        "improvement_suggestions": evaluation.get("improvement_suggestions", []),
        "skill_analysis": ctx.skill_analysis,
    }

    ctx.final_response = final_response

    duration = round((time.monotonic() - start_time) * 1000)
    ctx.trace.append({
        "agent": "orchestrator",
        "phase": "complete",
        "status": "success",
        "total_duration_ms": duration,
        "agent_count": len(agent_results),
    })

    logger.info(
        "Orchestrator: complete session=%s duration=%dms score=%d errors=%d",
        ctx.session_id, duration, final_response.get("overall_score", 0), len(ctx.errors),
    )

    return final_response


def _empty_evaluation() -> Dict[str, Any]:
    return {
        "overall_score": 0,
        "ats_score": 0,
        "strengths": [],
        "weaknesses": [],
        "gaps": [],
        "improvement_suggestions": [],
    }
