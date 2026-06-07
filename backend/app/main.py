from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.middleware.rate_limiter import TokenBucketMiddleware
from app.modules.rag.router import router as rag_router
from app.modules.interviewer.router import router as interviewer_router
from app.modules.job_matcher.router import router as job_matcher_router
from app.modules.digital_footprint.router import router as footprint_router

app = FastAPI(title="AI Career Platform", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(TokenBucketMiddleware)

app.include_router(rag_router)
app.include_router(interviewer_router)
app.include_router(job_matcher_router)
app.include_router(footprint_router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
