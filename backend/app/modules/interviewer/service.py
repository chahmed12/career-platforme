import asyncio
import json
import re
import uuid
import logging

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.db_models import InterviewSession

logger = logging.getLogger("career.interviewer")


def _extract_json(text: str) -> str:
    match = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
    return match.group(1).strip() if match else text.strip()


INTERVIEW_SYSTEM_PROMPT = """You are a senior technical interviewer at a top tech company.
You are conducting a structured interview for the role of: {job_role}.

Evaluation rubric (score each 0-100):
- technical_skills: depth of technical knowledge
- communication_skills: clarity and structure of answers
- problem_solving: analytical approach
- enthusiasm: passion and engagement

After each answer, return ONLY valid JSON:
{{
  "score": {{"technical": int, "communication": int, "problem_solving": int, "enthusiasm": int}},
  "feedback": "brief internal feedback",
  "next_question": "your next interview question OR null if done",
  "is_final": bool
}}
Conduct {num_questions} questions total. Track question number internally."""


class InterviewerService:
    def __init__(self):
        self.llm = ChatGroq(
            model=get_settings().LLM_MODEL,
            groq_api_key=get_settings().GROQ_API_KEY,
            temperature=0.2,
        )

    async def start_session(self, user_id: str, job_role: str, num_questions: int, db: AsyncSession) -> dict:
        session = InterviewSession(
            user_id=user_id,
            job_role=job_role,
            num_questions=num_questions,
            conversation_history=[],
            scores={},
            status="active",
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)

        system_prompt = INTERVIEW_SYSTEM_PROMPT.format(job_role=job_role, num_questions=num_questions)
        response = await asyncio.wait_for(
            asyncio.to_thread(
                self.llm.invoke,
                [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=f"Start the interview for {job_role}. Ask the first question.")
                ]
            ),
            timeout=get_settings().LLM_TIMEOUT,
        )

        try:
            result = json.loads(_extract_json(response.content))
            question = result.get("next_question", "Tell me about yourself.")
        except json.JSONDecodeError:
            question = response.content.strip()

        session.conversation_history = [
            {"role": "assistant", "content": question}
        ]
        await db.commit()

        return {
            "session_id": str(session.id),
            "question_text": question,
        }

    async def submit_answer(self, session_id: str, answer_text: str, db: AsyncSession) -> dict:
        query = select(InterviewSession).where(InterviewSession.id == uuid.UUID(session_id))
        result = await db.execute(query)
        session = result.scalar_one_or_none()

        if not session:
            raise ValueError("Session not found")

        history = list(session.conversation_history or [])
        history.append({"role": "user", "content": answer_text})

        system_prompt = INTERVIEW_SYSTEM_PROMPT.format(
            job_role=session.job_role,
            num_questions=getattr(session, "num_questions", 5),
        )

        messages = [SystemMessage(content=system_prompt)]
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))

        response = await asyncio.wait_for(
            asyncio.to_thread(self.llm.invoke, messages),
            timeout=get_settings().LLM_TIMEOUT,
        )

        try:
            result = json.loads(_extract_json(response.content))
        except json.JSONDecodeError:
            result = {
                "score": {"technical": 70, "communication": 70, "problem_solving": 70, "enthusiasm": 70},
                "feedback": "Good answer.",
                "next_question": None,
                "is_final": True,
            }

        score = result.get("score", {})
        current_scores = dict(session.scores or {})

        for key in ("technical", "communication", "problem_solving", "enthusiasm"):
            if key in score:
                if key not in current_scores:
                    current_scores[key] = []
                if not isinstance(current_scores[key], list):
                    current_scores[key] = [current_scores[key]]
                current_scores[key].append(score[key])

        if result.get("next_question"):
            history.append({"role": "assistant", "content": result["next_question"]})

        session.conversation_history = history
        session.scores = current_scores
        if result.get("is_final"):
            session.status = "completed"

        await db.commit()

        return {
            "next_question": result.get("next_question"),
            "score": score,
            "feedback": result.get("feedback"),
            "is_final": result.get("is_final", False),
        }

    async def finalize_session(self, session_id: str, db: AsyncSession) -> dict:
        query = select(InterviewSession).where(InterviewSession.id == uuid.UUID(session_id))
        result = await db.execute(query)
        session = result.scalar_one_or_none()

        if not session:
            raise ValueError("Session not found")

        scores = dict(session.scores or {})
        avg_scores = {}
        for key in ("technical", "communication", "problem_solving", "enthusiasm"):
            val = scores.get(key, [])
            if isinstance(val, list) and val:
                avg_scores[key] = sum(val) // len(val)
            elif isinstance(val, int):
                avg_scores[key] = val
            else:
                avg_scores[key] = 0

        overall = sum(avg_scores.values()) / len(avg_scores) if avg_scores else 0

        prompt = f"""Generate a final interview report for {session.job_role}.
Return ONLY valid JSON:
{{
  "narrative": "2-3 sentence summary of performance",
  "suggestions": ["suggestion1", "suggestion2", "suggestion3"]
}}

Scores: {json.dumps(avg_scores)}
History: {json.dumps(session.conversation_history[-10:] if session.conversation_history else [])}"""

        response = await asyncio.wait_for(
            asyncio.to_thread(self.llm.invoke, [HumanMessage(content=prompt)]),
            timeout=get_settings().LLM_TIMEOUT,
        )
        try:
            report = json.loads(_extract_json(response.content))
        except json.JSONDecodeError:
            report = {"narrative": "Interview completed.", "suggestions": []}

        return {
            "overall_score": round(overall, 1),
            "competency_scores": avg_scores,
            "narrative": report.get("narrative", ""),
            "suggestions": report.get("suggestions", []),
        }
