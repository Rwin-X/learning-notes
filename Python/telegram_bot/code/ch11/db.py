import os

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine


def database_url() -> str:
    # PostgreSQL: postgresql+asyncpg://user:password@localhost:5432/botdb
    return os.getenv("DATABASE_URL", "sqlite+aiosqlite:///bot.db")


def make_engine(url: str | None = None) -> AsyncEngine:
    return create_async_engine(url or database_url(), pool_pre_ping=True)


def make_sessions(engine: AsyncEngine) -> async_sessionmaker:
    return async_sessionmaker(engine, expire_on_commit=False)
