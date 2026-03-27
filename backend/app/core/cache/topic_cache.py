import json
from pathlib import Path
from redis.asyncio import Redis
from app.core.logging import get_logger
from app.core.config import get_settings
from app.core.cache.utils import orm_to_dict
from app.core.cache.keys import TopicCacheKey
from app.db.models import Topic

logger = get_logger(__name__)
settings = get_settings()

SCRIPT_DIR = Path(__file__).resolve().parent / "scripts"
LIKE_COUNT_LUA = (SCRIPT_DIR / "like_count.lua").read_text(encoding="utf-8")
VOTE_RESULTS_LUA = (SCRIPT_DIR / "vote_results.lua").read_text(encoding="utf-8")


class TopicCache:
    @staticmethod
    async def get_topic_cache(redis: Redis, topic_id: int) -> dict | None:
        key = TopicCacheKey.topic(topic_id)
        topic_dict = await redis.get(key)
        if topic_dict is None:
            return None
        return json.loads(topic_dict)

    @staticmethod
    async def get_like_count_cache(redis: Redis, topic_id: int) -> int | None:
        key = TopicCacheKey.like_count(topic_id)
        like_count = await redis.get(key)
        if like_count is None:
            return None
        return int(like_count)

    @staticmethod
    async def get_vote_results_cache(
        redis: Redis, topic_id: int
    ) -> dict[int, int] | None:
        key = TopicCacheKey.vote_results(topic_id)
        vote_results = await redis.hgetall(key)

        if not vote_results:
            # logger.debug("get_vote_results_cache에서 vote_results가 None")
            return None
        # logger.debug("get_vote_results_cache 에서 vote_result:%s", vote_results)
        return {int(k): int(v) for k, v in vote_results.items()}

    @staticmethod
    async def store_topic_cache(redis: Redis, topic: Topic) -> None:
        key = TopicCacheKey.topic(topic.topic_id)
        topic_dict = orm_to_dict(topic, json_safe=True)
        await redis.set(
            key, json.dumps(topic_dict), ex=settings.topic_cache_expire_seconds
        )

    @staticmethod
    async def store_like_count_cache(
        redis: Redis, *, topic_id: int, like_count: int
    ) -> None:
        key = TopicCacheKey.like_count(topic_id)
        await redis.set(key, like_count, ex=settings.mutable_cache_expire_seconds)

    @staticmethod
    async def store_vote_results_cache(
        redis: Redis, *, topic_id: int, vote_results: dict[int, int]
    ) -> None:
        key = TopicCacheKey.vote_results(topic_id)

        if not vote_results:
            logger.warning("abnormal vote_results")
            return

        cache_data = {str(k): v for k, v in vote_results.items()}

        async with redis.pipeline(transaction=True) as pipe:
            pipe.delete(key)
            pipe.hset(key, mapping=cache_data)
            pipe.expire(key, settings.mutable_cache_expire_seconds)
            await pipe.execute()

    @staticmethod
    async def update_like_count_cache(
        redis: Redis, *, topic_id: int, delta: int
    ) -> None:
        key = TopicCacheKey.like_count(topic_id)

        try:
            result = await redis.eval(
                LIKE_COUNT_LUA, 1, key, delta, settings.mutable_cache_expire_seconds
            )

            if result is not None:
                logger.debug(
                    "cache: like_count updated: topic_id=%s, result=%s",
                    topic_id,
                    result,
                )
            else:
                logger.debug("cache: like_count update skipped: topic_id=%s", topic_id)

        except Exception as e:
            logger.warning(
                "cache: like_count update error topic_id=%s delta=%s err=%s",
                topic_id,
                delta,
                e,
            )
            await redis.delete(key)

    @staticmethod
    async def update_vote_results_cache(
        redis: Redis, *, topic_id: int, vote_index: int
    ) -> None:
        key = TopicCacheKey.vote_results(topic_id)
        try:
            result = await redis.eval(
                VOTE_RESULTS_LUA,
                1,
                key,
                vote_index,
                settings.mutable_cache_expire_seconds,
            )

            if result is not None:
                logger.debug(
                    "cache: vote_results updated: topic_id=%s, result=%s",
                    topic_id,
                    result,
                )
            else:
                logger.debug(
                    "cache: vote_results update skipped: topic_id=%s", topic_id
                )
            # logger.debug(
            #     "cache: vote_results update success: topic_id=%s, vote_index=%s",
            #     topic_id,
            #     vote_index,
            # )
        except Exception as e:
            logger.warning(
                "cache: vote_results update error topic_id=%s vote_index=%s err=%s",
                topic_id,
                vote_index,
                e,
            )
            await redis.delete(key)
