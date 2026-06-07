from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    GROQ_API_KEY: str
    DEEPGRAM_API_KEY: str
    GITHUB_TOKEN: str
    SECRET_KEY: str

    class Config:
        env_file = ".env"


settings = Settings()
