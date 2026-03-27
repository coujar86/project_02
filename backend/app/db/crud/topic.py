from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func
from sqlalchemy.sql import Select
from app.db.models import Topic, TopicLike, Vote
from app.db.schemas import TopicCreate


class TopicCrud:
    @staticmethod
    async def get_by_id(db: AsyncSession, topic_id: int) -> Topic | None:
        return await db.get(Topic, topic_id)

    @staticmethod
    async def create(
        db: AsyncSession, *, user_id: int, topic_data: TopicCreate
    ) -> Topic:
        topic_dict = topic_data.model_dump()
        topic_dict["user_id"] = user_id
        new_topic = Topic(**topic_dict)

        db.add(new_topic)
        await db.flush()
        return new_topic

    @staticmethod
    async def count_by_user_id(db: AsyncSession, user_id: int) -> int:
        result = await db.execute(
            select(func.count(Topic.topic_id)).where(Topic.user_id == user_id)
        )
        return result.scalar_one()

    @staticmethod
    async def get_all_with_keyset_query(
        db: AsyncSession,
        *,
        category: str | None = None,
        search: str | None = None,
        last_created: datetime | None = None,
        last_topic_id: int | None = None,
        limit: int,
    ) -> list[Topic]:
        stmt = select(Topic)
        stmt = TopicCrud._base_query_filter(stmt, category, search)
        stmt = TopicCrud._build_created_query(stmt, last_created, last_topic_id, limit)

        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get_all_with_offset_query(
        db: AsyncSession,
        *,
        sort: str,
        category: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int,
    ) -> list[Topic]:
        stmt = select(Topic)
        stmt = TopicCrud._base_query_filter(stmt, category, search)

        if sort == "like_count":
            stmt = TopicCrud._build_like_count_query(stmt, offset, limit)
        elif sort == "vote_count":
            stmt = TopicCrud._build_vote_count_query(stmt, offset, limit)

        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def count_all_with_filters(
        db: AsyncSession, *, category: str | None = None, search: str | None = None
    ) -> int:
        stmt = select(func.count(Topic.topic_id))
        stmt = TopicCrud._base_query_filter(stmt=stmt, category=category, search=search)

        result = await db.execute(stmt)
        return result.scalar_one()

    @staticmethod
    def _base_query_filter(
        stmt: Select,
        category: str | None = None,
        search: str | None = None,
    ) -> Select:
        if category:
            stmt = stmt.where(Topic.category == category)

        if search:
            stmt = stmt.where(
                or_(
                    Topic.title.ilike(f"%{search}%"),
                    Topic.description.ilike(f"%{search}%"),
                )
            )
        return stmt

    @staticmethod
    def _build_created_query(
        stmt: Select,
        last_created: datetime | None,
        last_topic_id: int | None,
        limit: int,
    ) -> Select:
        if last_created is not None and last_topic_id is not None:
            stmt = stmt.where(
                or_(
                    Topic.created_at < last_created,
                    and_(
                        Topic.created_at == last_created, Topic.topic_id < last_topic_id
                    ),
                )
            )

        stmt = stmt.order_by(Topic.created_at.desc(), Topic.topic_id.desc())
        stmt = stmt.limit(limit)
        return stmt

    @staticmethod
    def _build_like_count_query(stmt: Select, offset: int, limit: int) -> Select:
        like_count_subq = (
            select(
                TopicLike.topic_id,
                func.count(TopicLike.like_id).label("like_count"),
            )
            .group_by(TopicLike.topic_id)
            .subquery("likes_subq")
        )
        stmt = stmt.outerjoin(
            like_count_subq, Topic.topic_id == like_count_subq.c.topic_id
        ).order_by(
            func.coalesce(like_count_subq.c.like_count, 0).desc(),
            Topic.created_at.desc(),
            Topic.topic_id.desc(),
        )
        stmt = stmt.offset(offset).limit(limit)
        return stmt

    @staticmethod
    def _build_vote_count_query(stmt: Select, offset: int, limit: int) -> Select:
        vote_count_subq = (
            select(
                Vote.topic_id,
                func.count(Vote.vote_id).label("vote_count"),
            )
            .group_by(Vote.topic_id)
            .subquery("votes_subq")
        )
        stmt = stmt.outerjoin(
            vote_count_subq, Topic.topic_id == vote_count_subq.c.topic_id
        ).order_by(
            func.coalesce(vote_count_subq.c.vote_count, 0).desc(),
            Topic.created_at.desc(),
            Topic.topic_id.desc(),
        )
        stmt = stmt.offset(offset).limit(limit)
        return stmt

    # Unused
    # @staticmethod
    # async def delete_by_id(db: AsyncSession, topic_id: int) -> bool:
    #     topic = await db.get(Topic, topic_id)
    #     if topic:
    #         await db.delete(topic)
    #         await db.flush()
    #         return True
    #     return False
