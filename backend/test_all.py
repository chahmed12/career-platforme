import httpx

base = "http://localhost:8000"

# 1. Health
r = httpx.get(f"{base}/api/health", timeout=10)
print(f"Health: {r.status_code} {r.json()}")

# 2. JobMatcher
r = httpx.post(f"{base}/api/job-matcher/match", json={"resume_text": "Python developer FastAPI Docker", "location": ""}, timeout=60)
dj = r.json()
print(f"JobMatcher: {r.status_code} {len(dj.get('matched_jobs',[]))} jobs")

# 3. Footprint with real user
r = httpx.post(f"{base}/api/footprint/analyze", json={"username": "torvalds"}, timeout=60)
df = r.json()
print(f"Footprint: {r.status_code}")
print(f"  summary: {df.get('professional_summary','')[:100]}")
print(f"  strengths: {df.get('technical_strengths',[])}")
print(f"  languages: {df.get('top_languages',[])}")
print(f"  improvements: {len(df.get('profile_improvements',[]))} items")

# 4. Interviewer start
r = httpx.post(f"{base}/api/interviewer/start", json={"user_id": "u1", "job_role": "Python Developer", "num_questions": 3}, timeout=60)
print(f"Interviewer start: {r.status_code}")
if r.status_code == 200:
    print(f"  question: {r.json().get('question_text','')[:80]}")
