from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text

from app.core.config import get_settings


engine = create_async_engine(
    get_settings().DATABASE_URL,
    echo=False,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)


async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def ensure_pgvector_extension():
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.commit()


async def ensure_pg_trgm_extension():
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
        await conn.commit()


async def ensure_skill_name_trgm_index():
    async with engine.begin() as conn:
        await conn.execute(text("""
            CREATE INDEX IF NOT EXISTS ix_skill_nodes_name_trgm
            ON skill_nodes USING gin (name gin_trgm_ops)
        """))


async def init_db():
    await ensure_pgvector_extension()
    await ensure_pg_trgm_extension()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await ensure_skill_name_trgm_index()


async def get_session() -> AsyncSession:
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
