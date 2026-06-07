import httpx, os

token = os.environ.get("GITHUB_TOKEN", "MISSING")
print(f"Token starts with: {token[:10]}..." if token != "MISSING" else "Token: MISSING")

headers = {"Authorization": f"token {token}"}

r = httpx.get("https://api.github.com/users/octocat", headers=headers)
print(f"REST /users/octocat: {r.status_code}")
if r.status_code != 200:
    print(r.text[:400])

q = """query($login: String!) {
  user(login: $login) {
    pinnedItems(first: 3, types: REPOSITORY) {
      nodes { ... on Repository { name } }
    }
  }
}"""
r = httpx.post("https://api.github.com/graphql", json={"query": q, "variables": {"login": "octocat"}}, headers=headers)
print(f"GraphQL: {r.status_code}")
data = r.json()
if "errors" in data:
    print("Errors:", data["errors"])
print("user field:", data.get("data", {}).get("user"))
