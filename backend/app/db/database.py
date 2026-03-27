from typing import AsyncGenerator
from fastapi import Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import create_engine
from app.core.config import get_settings
from app.db.models import Base

settings = get_settings()

sync_engine = create_engine(
    settings.sync_database_url,
    pool_recycle=200,
    pool_pre_ping=True,
)

async_engine = create_async_engine(
    settings.database_url,
    pool_size=10,
    max_overflow=0,
    pool_timeout=10,
    pool_recycle=3600,
    pool_pre_ping=True,
    echo=False,
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def get_redis(request: Request) -> Redis:
    return request.app.state.redis
