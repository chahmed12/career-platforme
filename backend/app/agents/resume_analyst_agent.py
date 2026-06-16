import asyncio
import json
import re
import time
import logging
import hashlib

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.base import AgentContext, AgentResult, AgentStatus
from app.rag.cache import get_llm_cache, set_llm_cache
from app.core.config import get_settings

logger = logging.getLogger("career.agent.resume_analyst")

SYSTEM_PROMPT = """You are an expert ATS (Applicant Tracking System) specialist and senior career coach.

You analyze resume content against a target job role with professional precision.

Your analysis must be:
- FACTUAL: Base every score on specific evidence from the resume
- SPECIFIC: Reference actual technologies, roles, and achievements mentioned
- ACTIONABLE: Every suggestion must be implementable
- HONEST: Don't inflate scores; be critical where warranted

Evaluation rubrics:

1. OVERALL_SCORE (0-100):
   - 90+: Ready for senior role at top companies
   - 70-89: Strong candidate, minor gaps
   - 50-69: Decent foundation, significant gaps remain
   - 30-49: Major gaps need addressing
   - 0-29: Does not meet minimum requirements

2. ATS_SCORE (0-100):
   - Measures keyword alignment with the job description
   - Penalizes missing key terms and weak formatting
   - Rewards quantified achievements and relevant technologies

Return ONLY valid JSON with this exact structure:
{
  "overall_score": <int>,
  "ats_score": <int>,
  "strengths": ["Specific strength with evidence from resume"],
  "weaknesses": ["Specific weakness with evidence"],
  "gaps": ["Missing skill or experience relative to job role"],
  "improvement_suggestions": ["Actionable suggestion with expected impact"]
}"""


async def run_resume_analyst(ctx: AgentContext) -> AgentResult:
    logger.info("ResumeAnalystAgent: starting analysis for role=%s", ctx.job_role)
    start_time = time.monotonic()

    session_id = ctx.session_id
    text_hash = hashlib.sha256((ctx.resume_text[:1000] + ctx.job_role).encode()).hexdigest()[:16]

    cached = await get_llm_cache(session_id, "resume_analysis", text_hash)
    if cached:
        logger.info("ResumeAnalystAgent: cache HIT for session=%s", session_id)
        return AgentResult(
            status=AgentStatus.SUCCESS,
            output=cached.response,
            metadata={"cached": True},
            duration_ms=0,
        )

    try:
        llm = ChatGroq(
            model=get_settings().LLM_MODEL,
            groq_api_key=get_settings().GROQ_API_KEY,
            temperature=get_settings().LLM_TEMPERATURE,
            max_tokens=get_settings().LLM_MAX_TOKENS,
        )

        context_str = ctx.metadata.get("context_for_llm", ctx.resume_text[:6000])

        human_prompt = f"""Target Job Role: {ctx.job_role}

Resume Sections (extracted):
{context_str[:5000]}

Analyze this resume against the job role and return the structured JSON evaluation."""

        response = await asyncio.wait_for(
            asyncio.to_thread(
                llm.invoke,
                [
                    SystemMessage(content=SYSTEM_PROMPT),
                    HumanMessage(content=human_prompt),
                ],
            ),
            timeout=get_settings().LLM_TIMEOUT,
        )

        try:
            raw = response.content
            match = re.search(r'```(?:json)?\s*([\s\S]*?)```', raw)
            json_str = match.group(1).strip() if match else raw.strip()
            evaluation = json.loads(json_str)
        except (json.JSONDecodeError, AttributeError) as e:
            logger.error("ResumeAnalystAgent: JSON parse failed: %s", e)
            evaluation = _fallback_evaluation()

        required_keys = ["overall_score", "ats_score", "strengths", "weaknesses", "gaps", "improvement_suggestions"]
        for key in required_keys:
            if key not in evaluation:
                evaluation[key] = _default_for_key(key)

        evaluation["overall_score"] = max(0, min(100, int(evaluation.get("overall_score", 0))))
        evaluation["ats_score"] = max(0, min(100, int(evaluation.get("ats_score", 0))))

        await set_llm_cache(session_id, "resume_analysis", text_hash, evaluation)

        elapsed = (time.monotonic() - start_time) * 1000
        return AgentResult(
            status=AgentStatus.SUCCESS,
            output=evaluation,
            duration_ms=elapsed,
        )

    except Exception as e:
        elapsed = (time.monotonic() - start_time) * 1000
        logger.error("ResumeAnalystAgent: failed: %s", e, exc_info=True)
        return AgentResult(
            status=AgentStatus.FAILED,
            output=_fallback_evaluation(),
            error=str(e),
            duration_ms=elapsed,
        )


def _fallback_evaluation() -> dict:
    return {
        "overall_score": 50,
        "ats_score": 50,
        "strengths": ["Analysis temporarily unavailable — please try again"],
        "weaknesses": [],
        "gaps": [],
        "improvement_suggestions": ["Re-submit your resume for analysis"],
    }


def _default_for_key(key: str):
    defaults = {
        "overall_score": 50,
        "ats_score": 50,
        "strengths": [],
        "weaknesses": [],
        "gaps": [],
        "improvement_suggestions": [],
    }
    return defaults.get(key, "")
