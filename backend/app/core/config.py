from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str = "postgresql+asyncpg://user:password@postgres:5432/careerdb"
    REDIS_URL: str = "redis://redis:6379/0"
    GROQ_API_KEY: str = ""
    GITHUB_TOKEN: str = ""
    SECRET_KEY: str = "dev-key-change-in-production"

    RATE_LIMIT_DEFAULT_CAPACITY: int = 10
    RATE_LIMIT_DEFAULT_REFILL: float = 2.0

    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 160
    TOP_K_RETRIEVAL: int = 8
    HYBRID_SEARCH_ALPHA: float = 0.7

    LLM_MODEL: str = "llama-3.1-8b-instant"
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 4096
    LLM_TIMEOUT: int = 60

    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001"
    GRAPH_MAX_HOPS: int = 3
    CACHE_TTL_SECONDS: int = 3600
    CACHE_PREFIX: str = "career:"

    def validate_required(self):
        missing = []
        if not self.GROQ_API_KEY:
            missing.append("GROQ_API_KEY")
        if not self.DATABASE_URL:
            missing.append("DATABASE_URL")
        if missing:
            import logging
            logging.warning("Missing required settings: %s", ", ".join(missing))


@lru_cache()
def get_settings() -> Settings:
    s = Settings()
    s.validate_required()
    return s
