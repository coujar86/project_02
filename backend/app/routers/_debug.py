from fastapi import APIRouter, Depends
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import get_logger
from app.core.config import get_settings
from app.db.database import get_db, get_redis


logger = get_logger("Debug_point")
settings = get_settings()
router = APIRouter(prefix="/debug", tags=["Debug"])


@router.get("/redis")
async def test_redis(redis: Redis = Depends(get_redis)):
    await redis.set("test_key", "test_value", ex=10)
    val = await redis.get("test_key")
    return {"ok": val}


@router.get("/db")
async def ping_db(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT 1"))
    one = result.scalar_one()
    return {"ok": True, "ping": one}
