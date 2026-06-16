import asyncio
import json
import re
from typing import List, Dict, Set, Tuple
from dataclasses import dataclass

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from app.core.config import get_settings
from app.core.nlp import get_nlp





TECH_SKILL_KEYWORDS: Set[str] = {
    "python", "react", "docker", "fastapi", "postgresql", "redis",
    "typescript", "javascript", "node.js", "aws", "gcp", "kubernetes",
    "sql", "mongodb", "graphql", "rest", "git", "ci/cd",
    "machine learning", "deep learning", "nlp", "tensorflow", "pytorch",
    "java", "go", "rust", "c++", "c#", "ruby", "php", "swift",
    "kotlin", "scala", "r", "matlab", "django", "flask", "spring",
    "angular", "vue.js", "next.js", "tailwind", "bootstrap",
    "terraform", "ansible", "jenkins", "github actions", "gitlab ci",
    "prometheus", "grafana", "elasticsearch", "kafka", "rabbitmq",
    "docker compose", "nginx", "apache", "linux", "bash",
    "agile", "scrum", "kanban", "jira", "confluence",
    "microservices", "serverless", "event-driven", "domain-driven design",
    "tdd", "unit testing", "integration testing", "e2e testing",
    "pytest", "jest", "mocha", "cypress", "selenium",
    "sqlalchemy", "alembic", "celery", "rabbitmq", "grpc",
    "webpack", "vite", "babel", "eslint", "prettier",
    "firebase", "supabase", "heroku", "digitalocean", "azure",
}

DOMAIN_KNOWLEDGE_PROMPT = """You are a skill extraction specialist. Analyze the following resume text and extract:
1. TECHNICAL SKILLS - programming languages, frameworks, tools, platforms
2. SOFT SKILLS - leadership, communication, teamwork, etc.
3. DOMAINS - finance, healthcare, e-commerce, etc.
4. ROLES - job titles the person has held

Return ONLY valid JSON with this structure:
{
  "technical_skills": ["skill1", "skill2"],
  "soft_skills": ["skill1", "skill2"],
  "domains": ["domain1"],
  "roles": ["role1", "role2"]
}"""


@dataclass
class ExtractedEntities:
    technical_skills: List[str]
    soft_skills: List[str]
    domains: List[str]
    roles: List[str]
    all_skills: List[str]

    def to_dict(self) -> dict:
        return {
            "technical_skills": self.technical_skills,
            "soft_skills": self.soft_skills,
            "domains": self.domains,
            "roles": self.roles,
        }


def extract_entities_spacy(text: str) -> Dict[str, List[str]]:
    doc = get_nlp()(text[:5000])
    found: Dict[str, List[str]] = {
        "technical_skills": [],
        "soft_skills": [],
        "domains": [],
        "roles": [],
    }

    for ent in doc.ents:
        label = ent.label_
        text_lower = ent.text.lower()
        if label == "ORG":
            found["domains"].append(ent.text)
        elif label in ("PERSON", "GPE", "DATE"):
            continue
        elif text_lower in TECH_SKILL_KEYWORDS:
            found["technical_skills"].append(ent.text)

    for token in doc:
        if token.text.lower() in TECH_SKILL_KEYWORDS and token.text not in found["technical_skills"]:
            found["technical_skills"].append(token.text)

    text_lower_all = text.lower()
    existing_set = {s.lower() for s in found["technical_skills"]}
    for kw in TECH_SKILL_KEYWORDS:
        if kw not in text_lower_all:
            continue
        if any(kw in e or e in kw for e in existing_set):
            continue
        found["technical_skills"].append(kw.title())
        existing_set.add(kw)

    return found


def _extract_json(text: str) -> str:
    match = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
    return match.group(1).strip() if match else text.strip()


class EntityExtractor:
    def __init__(self):
        self.llm = ChatGroq(
            model=get_settings().LLM_MODEL,
            groq_api_key=get_settings().GROQ_API_KEY,
            temperature=0.0,
        )

    async def extract_from_text(self, text: str) -> ExtractedEntities:
        spacy_entities = await asyncio.to_thread(extract_entities_spacy, text)

        truncated = text[:4000]
        llm_result = await asyncio.wait_for(
            asyncio.to_thread(
                self.llm.invoke,
                [
                    SystemMessage(content=DOMAIN_KNOWLEDGE_PROMPT),
                    HumanMessage(content=f"Resume text:\n\n{truncated}"),
                ],
            ),
            timeout=get_settings().LLM_TIMEOUT,
        )

        try:
            llm_entities = json.loads(_extract_json(llm_result.content))
        except (json.JSONDecodeError, KeyError):
            llm_entities = {
                "technical_skills": [],
                "soft_skills": [],
                "domains": [],
                "roles": [],
            }

        merged_tech = list(set(
            [s.strip() for s in spacy_entities.get("technical_skills", [])]
            + [s.strip() for s in llm_entities.get("technical_skills", [])]
        ))

        return ExtractedEntities(
            technical_skills=merged_tech,
            soft_skills=list(set(llm_entities.get("soft_skills", []))),
            domains=list(set(spacy_entities.get("domains", []) + llm_entities.get("domains", []))),
            roles=list(set(llm_entities.get("roles", []))),
            all_skills=merged_tech + [s for s in llm_entities.get("soft_skills", [])],
        )
