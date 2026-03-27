from app.core.logging import get_logger

logger = get_logger(__name__)

import re
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.cache.topic_cache import TopicCache
from app.db.models import Topic
from app.db.crud import VoteCrud, TopicCrud
from app.db.schemas import VoteCreate, VoteRead
from app.services.topic import TopicService


class VoteService:
    @staticmethod
    async def create(
        db: AsyncSession, redis: Redis, *, user_id: int, vote_data: VoteCreate
    ) -> VoteRead:
        topic = await TopicCrud.get_by_id(db, topic_id=vote_data.topic_id)
        if not topic:
            raise HTTPException(detail="해당 토픽을 찾을 수 없습니다.", status_code=404)

        if TopicService.is_topic_closed(topic.expires_at):
            raise HTTPException(
                detail="이미 투표가 마감된 토픽입니다.", status_code=403
            )

        if not (0 <= vote_data.vote_index < len(topic.vote_options)):
            raise HTTPException(detail="잘못된 접근입니다.", status_code=403)

        existing = await VoteCrud.get_by_user_and_topic(
            db, user_id=user_id, topic_id=vote_data.topic_id
        )
        if existing:
            raise HTTPException(detail="이미 투표하셨습니다.", status_code=400)

        try:
            vote = await VoteCrud.create(db, user_id=user_id, vote_data=vote_data)
            await db.commit()
            await db.refresh(vote)
        except Exception:
            await db.rollback()
            raise

        await TopicCache.update_vote_results_cache(
            redis, topic_id=vote.topic_id, vote_index=vote.vote_index
        )

        return VoteRead.model_validate(vote)

    @staticmethod
    async def get_all_by_user_id(db: AsyncSession, user_id: int) -> list[VoteRead]:
        votes = await VoteCrud.get_all_by_user_id(db, user_id=user_id)
        return [VoteRead.model_validate(v) for v in votes]

    @staticmethod
    async def get_statistics(
        db: AsyncSession, *, topic_id: int, time_range: str, interval: str | None
    ):
        topic = await TopicCrud.get_by_id(db, topic_id=topic_id)
        if not topic:
            raise HTTPException(detail="해당 토픽을 찾을 수 없습니다.", status_code=404)

        delta = VoteService._parse_interval(time_range)

        if interval:
            interval_delta = VoteService._parse_interval(interval)
            return await VoteService._get_time_series_stats(
                db, topic=topic, delta=delta, interval_delta=interval_delta
            )
        else:
            return await VoteService._get_aggregated_stats(db, topic=topic, delta=delta)

    @staticmethod
    async def _get_time_series_stats(
        db: AsyncSession, *, topic: Topic, delta: timedelta, interval_delta: timedelta
    ):
        now = datetime.now(timezone.utc)
        start_time = now - delta
        option_len = len(topic.vote_options)

        votes = await VoteCrud.get_all_by_topic_id_and_range(
            db, topic_id=topic.topic_id, delta=delta
        )

        pointer = 0
        cumulative_counts = {i: 0 for i in range(option_len)}
        result = {}
        current_time = start_time

        while current_time < now:
            next_time = current_time + interval_delta
            while (
                pointer < len(votes)
                and votes[pointer].created_at.astimezone(timezone.utc) < next_time
            ):
                vote = votes[pointer]
                cumulative_counts[vote.vote_index] += 1
                pointer += 1

            result[current_time.isoformat()] = VoteService._format_vote_counts(
                cumulative_counts
            )
            current_time = next_time

        return result

    @staticmethod
    async def _get_aggregated_stats(
        db: AsyncSession, *, topic: Topic, delta: timedelta
    ):
        votes = await VoteCrud.get_all_by_topic_id_and_range(
            db, topic_id=topic.topic_id, delta=delta
        )
        counts = {i: 0 for i in range(len(topic.vote_options))}
        for v in votes:
            counts[v.vote_index] += 1
        return VoteService._format_vote_counts(counts)

    @staticmethod
    def _format_vote_counts(
        counts: dict[int, int],
    ) -> dict[str, dict[str, float | int]]:
        total = sum(counts.values())
        return {
            str(i): {
                "count": counts[i],
                "percent": round(counts[i] / total * 100, 2) if total else 0,
            }
            for i in counts
        }

    @staticmethod
    def _parse_interval(interval_str: str) -> timedelta:
        match = re.fullmatch(r"(\d+)([smhdw])", interval_str)
        if not match:
            raise HTTPException(detail="유효하지 않은 형식", status_code=400)
        value, unit = match.groups()
        value = int(value)
        return {
            "s": timedelta(seconds=value),
            "m": timedelta(minutes=value),
            "h": timedelta(hours=value),
            "d": timedelta(days=value),
            "w": timedelta(weeks=value),
        }[unit]
