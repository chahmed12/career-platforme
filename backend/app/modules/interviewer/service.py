import asyncio
import json
import re
import uuid
from typing import Optional, Dict, List

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.db_models import InterviewSession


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
        self.llm = ChatGroq(model="llama-3.1-8b-instant", groq_api_key=settings.GROQ_API_KEY)

    async def start_session(self, user_id: str, job_role: str, num_questions: int, db: AsyncSession) -> dict:
        session = InterviewSession(
            user_id=user_id,
            job_role=job_role,
            conversation_history=[],
            scores={"technical": 0, "communication": 0, "problem_solving": 0, "enthusiasm": 0, "_num_questions": num_questions},
            status="active",
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)

        system_prompt = INTERVIEW_SYSTEM_PROMPT.format(job_role=job_role, num_questions=num_questions)
        response = await asyncio.to_thread(
            self.llm.invoke,
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Start the interview for {job_role}. Ask the first question.")
            ]
        )

        try:
            result = json.loads(_extract_json(response.content))
            question = result.get("next_question", "Tell me about yourself.")
        except json.JSONDecodeError:
            question = response.content.strip()

        session.conversation_history = [
            {"role": "assistant", "content": question}
        ]
        session_id = str(session.id)
        await db.commit()

        return {
            "session_id": session_id,
            "question_text": question,
        }

    async def submit_answer(self, session_id: str, answer_text: Optional[str], db: AsyncSession) -> dict:
        query = select(InterviewSession).where(InterviewSession.id == uuid.UUID(session_id))
        result = await db.execute(query)
        session = result.scalar_one_or_none()

        if not session:
            raise ValueError("Session not found")

        history = session.conversation_history or []
        history.append({"role": "user", "content": answer_text})

        num_questions = (session.scores or {}).get("_num_questions", 5)
        system_prompt = INTERVIEW_SYSTEM_PROMPT.format(job_role=session.job_role, num_questions=num_questions)

        messages = [SystemMessage(content=system_prompt)]
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))

        response = await asyncio.to_thread(self.llm.invoke, messages)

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
        current_scores = session.scores or {}
        for key in score:
            if key in current_scores:
                old = current_scores[key]
                if isinstance(old, list):
                    current_scores[key] = old + [score[key]]
                else:
                    current_scores[key] = [old, score[key]]
            else:
                current_scores[key] = score[key]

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

        scores = session.scores or {}
        avg_scores = {}
        for key, val in scores.items():
            if isinstance(val, list) and val:
                avg_scores[key] = sum(val) // len(val)
            else:
                avg_scores[key] = val if isinstance(val, int) else 0

        overall = sum(avg_scores.values()) / len(avg_scores) if avg_scores else 0

        prompt = f"""Generate a final interview report for {session.job_role}.
Return ONLY valid JSON:
{{
  "narrative": "2-3 sentence summary of performance",
  "suggestions": ["suggestion1", "suggestion2", "suggestion3"]
}}

Scores: {json.dumps(avg_scores)}
History: {json.dumps(session.conversation_history[:10])}"""

        response = await asyncio.to_thread(self.llm.invoke, prompt)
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
