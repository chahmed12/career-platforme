import asyncio
import json
import re

import httpx
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from app.core.config import get_settings

GITHUB_REST = "https://api.github.com"
GITHUB_GRAPHQL = "https://api.github.com/graphql"


def _extract_json(text: str) -> str:
    match = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
    return match.group(1).strip() if match else text.strip()


class DigitalFootprintService:
    def __init__(self):
        settings = get_settings()
        self.llm = ChatGroq(model="llama-3.1-8b-instant", groq_api_key=settings.GROQ_API_KEY)

    async def get_github_profile(self, username: str) -> dict:
        settings = get_settings()
        headers = {"Authorization": f"token {settings.GITHUB_TOKEN}"}

        async with httpx.AsyncClient() as client:
            repos_resp = await client.get(
                f"{GITHUB_REST}/users/{username}/repos?sort=updated&per_page=20",
                headers=headers,
            )
            repos = repos_resp.json() if repos_resp.status_code == 200 else []

            graphql_query = """
            query($login: String!) {
              user(login: $login) {
                pinnedItems(first: 6, types: REPOSITORY) {
                  nodes {
                    ... on Repository {
                      name
                      description
                      stargazerCount
                      primaryLanguage { name }
                      url
                    }
                  }
                }
              }
            }
            """
            pinned_resp = await client.post(
                GITHUB_GRAPHQL,
                json={"query": graphql_query, "variables": {"login": username}},
                headers=headers,
            )
            pinned_data = pinned_resp.json()
            user_data = pinned_data.get("data", {}).get("user")
            pinned = user_data.get("pinnedItems", {}).get("nodes", []) if user_data else []

        return {"repos": repos, "pinned": pinned}

    async def generate_footprint_summary(self, username: str) -> dict:
        profile_data = await self.get_github_profile(username)

        prompt = f"""Analyze this GitHub profile data. Return ONLY valid JSON — no markdown, no code blocks.
{{
  "professional_summary": "2-3 sentence summary based on the actual data",
  "technical_strengths": ["extracted from repo languages and descriptions"],
  "top_languages": ["derived from repository language stats"],
  "profile_improvements": ["actionable suggestions based on profile gaps"]
}}

GitHub Data: {json.dumps(profile_data, indent=2)[:3000]}"""

        response = await asyncio.wait_for(
            asyncio.to_thread(self.llm.invoke, [HumanMessage(content=prompt)]),
            timeout=get_settings().LLM_TIMEOUT,
        )
        try:
            result = json.loads(_extract_json(response.content))
        except json.JSONDecodeError:
            result = {
                "professional_summary": f"GitHub profile analysis for {username}.",
                "technical_strengths": [],
                "top_languages": [],
                "profile_improvements": [],
            }

        # Normalize list fields in case LLM returns objects instead of strings
        for field in ["top_languages", "technical_strengths"]:
            items = result.get(field, [])
            if isinstance(items, list):
                result[field] = [
                    item["name"] if isinstance(item, dict) else str(item)
                    for item in items
                ]

        return result
