import json
from datetime import datetime
from redis.asyncio import Redis, WatchError
from app.core.config import get_settings


settings = get_settings()


def _build_refresh_session_key(user_id: int, jti: str) -> str:
    return f"refresh_token:{user_id}:{jti}"


async def store_refresh_session(
    redis: Redis,
    *,
    user_id: int,
    jti: str,
    now: datetime,
) -> None:
    key = _build_refresh_session_key(user_id, jti)
    session_data = {
        "jti": jti,
        "created_at": now.isoformat(),
        # "ip", "device" 로 다중 기기 로그인 기능 (포기함)
    }

    await redis.set(
        key,
        json.dumps(session_data),
        ex=settings.refresh_token_expire_seconds,
    )


async def verify_refresh_session(redis: Redis, *, user_id: int, jti: str) -> bool:
    key = _build_refresh_session_key(user_id, jti)
    if not await redis.get(key):
        return False

    return True


async def delete_refresh_session(redis: Redis, *, user_id: int, jti: str) -> bool:
    key = _build_refresh_session_key(user_id, jti)
    deleted = await redis.delete(key)
    return deleted > 0


async def delete_all_user_sessions(redis: Redis, user_id: int) -> int:
    pattern = f"refresh_token:{user_id}:*"
    cursor = 0
    deleted = 0

    while True:
        cursor, keys = await redis.scan(cursor=cursor, match=pattern, count=100)
        if keys:
            n = await redis.delete(*keys)
            deleted += n
        if cursor == 0:
            break

    return deleted


async def rotate_session(
    redis: Redis, *, user_id: int, old_jti: str, new_jti: str, now: datetime
) -> bool:
    old_key = _build_refresh_session_key(user_id, old_jti)
    new_key = _build_refresh_session_key(user_id, new_jti)
    session_data = {"jti": new_jti, "created_at": now.isoformat()}

    async with redis.pipeline(transaction=True) as pipe:
        try:
            await pipe.watch(old_key)
            old_session = await pipe.get(old_key)
            if old_session is None:
                await pipe.reset()
                return False

            pipe.multi()
            pipe.delete(old_key)
            pipe.set(
                new_key,
                json.dumps(session_data),
                ex=settings.refresh_token_expire_seconds,
            )
            await pipe.execute()
            return True

        except WatchError:
            return False
