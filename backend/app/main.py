import logging
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.core.config import get_settings
from app.core.database import init_db
from app.core.redis_client import redis_client

from app.middleware.rate_limiter import TokenBucketMiddleware
from app.modules.rag.router import router as rag_router
from app.modules.interviewer.router import router as interviewer_router
from app.modules.job_matcher.router import router as job_matcher_router
from app.modules.digital_footprint.router import router as footprint_router

logger = logging.getLogger("career")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database and extensions...")
    try:
        await init_db()
        logger.info("Database ready.")
    except Exception as e:
        logger.warning("Database init issue (may be normal first run): %s", e)

    logger.info("Connecting to Redis...")
    try:
        r = await redis_client.get_client()
        await r.ping()
        logger.info("Redis connected.")
    except Exception as e:
        logger.warning("Redis unavailable (degraded mode): %s", e)

    logger.info("API started — ready to serve requests.")
    yield
    await redis_client.close()
    logger.info("API shut down.")


app = FastAPI(
    title="AI Career Platform",
    description="Enterprise career platform with GraphRAG + Agentic AI",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(TokenBucketMiddleware)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.monotonic()
    response = await call_next(request)
    elapsed = round((time.monotonic() - start) * 1000)
    response.headers["X-Process-Time-Ms"] = str(elapsed)
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, (KeyboardInterrupt, SystemExit)):
        raise exc
    logger.error("Unhandled error on %s: %s", request.url.path, exc, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "path": request.url.path},
    )


app.include_router(rag_router)
app.include_router(interviewer_router)
app.include_router(job_matcher_router)
app.include_router(footprint_router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}
