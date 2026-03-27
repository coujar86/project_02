from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.models import Vote
from app.db.schemas import VoteCreate


class VoteCrud:
    @staticmethod
    async def get_by_user_and_topic(
        db: AsyncSession, *, user_id: int, topic_id: int
    ) -> Vote | None:
        result = await db.execute(
            select(Vote).where(Vote.user_id == user_id, Vote.topic_id == topic_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_all_by_user_id(db: AsyncSession, user_id: int) -> list[Vote]:
        result = await db.execute(select(Vote).where(Vote.user_id == user_id))
        return result.scalars().all()

    @staticmethod
    async def get_all_by_topic_id_and_range(
        db: AsyncSession,
        *,
        topic_id: int,
        delta: timedelta,
        order_by_created: bool = True
    ) -> list[Vote]:
        now = datetime.now(timezone.utc)
        start_time = now - delta

        base_query = select(Vote).where(
            Vote.topic_id == topic_id, Vote.created_at.between(start_time, now)
        )
        if order_by_created:
            base_query = base_query.order_by(Vote.created_at)

        result = await db.execute(base_query)
        return result.scalars().all()

    @staticmethod
    async def get_votes_by_topic_id(db: AsyncSession, topic_id: int) -> dict[int, int]:
        result = await db.execute(
            select(Vote.vote_index, func.count(Vote.vote_id).label("cnt"))
            .where(Vote.topic_id == topic_id)
            .group_by(Vote.vote_index)
        )
        rows = result.all()
        return {r.vote_index: r.cnt for r in rows}

    @staticmethod
    async def create(db: AsyncSession, *, user_id: int, vote_data: VoteCreate) -> Vote:
        vote = Vote(user_id=user_id, **vote_data.model_dump())
        db.add(vote)
        await db.flush()
        return vote
