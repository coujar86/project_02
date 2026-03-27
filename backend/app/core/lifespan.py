import redis.asyncio as redis
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.db.database import async_engine

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = redis.from_url(settings.redis_url, decode_responses=True)

    try:
        yield

    finally:
        await async_engine.dispose()
        await app.state.redis.aclose()
