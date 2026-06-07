# Module: Digital Footprint Generator

## Endpoint

**`POST /api/footprint/analyze`**

## Description

Analyzes a GitHub profile using both REST and GraphQL APIs, then generates an AI-powered professional summary, technical strengths, top languages, and improvement suggestions.

## Request

```json
{
  "username": "octocat"
}
```

## Response

```json
{
  "professional_summary": "Full-stack developer with 5+ years...",
  "technical_strengths": ["Python", "React", "System Design"],
  "top_languages": ["Python", "JavaScript", "TypeScript"],
  "profile_improvements": ["Add more documentation", "Pin your best projects"]
}
```

## Data Sources

### GitHub REST API
- `GET /users/{username}/repos` — Fetches 20 most recently updated public repositories (name, description, languages, stars, forks)

### GitHub GraphQL API
- Queries 6 pinned repositories (name, description, stargazer count, primary language, URL)

## AI Summary Generation

The collected GitHub data is sent to Groq (`llama-3.1-8b-instant`) which generates:
- Professional summary (2-3 sentences)
- Technical strengths list
- Top programming languages
- Profile improvement suggestions

## Implementation Notes

- Uses `httpx.AsyncClient` for non-blocking HTTP requests.
- GraphQL query fetches pinned items not available via REST.
- LLM response may wrap JSON in markdown code blocks; `_extract_json()` strips them before `json.loads()`.
- Handles `None` user gracefully (nonexistent GitHub usernames return a generic summary instead of crashing).
