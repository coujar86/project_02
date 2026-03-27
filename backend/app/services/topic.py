from datetime import datetime, timezone
from fastapi import HTTPException
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import get_logger
from app.core.cache.topic_cache import TopicCache
from app.db.models import Topic
from app.db.crud import TopicCrud, VoteCrud, LikeCrud, UserCrud
from app.db.schemas import (
    TopicCreate,
    TopicRead,
    TopicMainRead,
    TopicCursor,
    TopicListResponse,
)
from app.core.membership_manager import MembershipManager

logger = get_logger(__name__)


class TopicService:
    @staticmethod
    async def create(
        db: AsyncSession, *, user_id: int, topic_data: TopicCreate
    ) -> TopicRead:
        db_user = await UserCrud.get_by_id(db, user_id=user_id)
        if not await MembershipManager.can_user_post(db, db_user):
            raise HTTPException(detail="토픽 생성 개수 초과", status_code=403)
        try:
            db_topic = await TopicCrud.create(
                db, user_id=user_id, topic_data=topic_data
            )
            await db.commit()
            await db.refresh(db_topic)
            return await TopicService._build_topic_read(
                db, user_id=user_id, topic=db_topic
            )
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    async def get_by_id(
        db: AsyncSession, redis: Redis, *, topic_id: int, user_id: int | None
    ) -> TopicRead:
        db_topic = await TopicService._load_topic(db, redis, topic_id)
        vote_options = (
            db_topic["vote_options"]
            if isinstance(db_topic, dict)
            else db_topic.vote_options
        )

        like_count = await TopicService._load_like_count(db, redis, topic_id)
        vote_results = await TopicService._load_vote_results(
            db, redis, topic_id, vote_options
        )
        return await TopicService._build_topic_read(
            db,
            user_id=user_id,
            topic=db_topic,
            like_count=like_count,
            vote_results=vote_results,
        )

    @staticmethod
    async def get_all(
        db: AsyncSession,
        *,
        user_id: int | None = None,
        category: str | None = None,
        search: str | None = None,
        sort: str = "created_at",
        last_created: datetime | None = None,
        last_topic_id: int | None = None,
        page: int = 1,
        limit: int = 4,
    ) -> TopicListResponse:
        if sort == "created_at":
            if (last_created is None) != (last_topic_id is None):
                raise HTTPException(detail="잘못된 매개변수", status_code=400)
            use_cursor = True
            db_topics = await TopicCrud.get_all_with_keyset_query(
                db,
                category=category,
                search=search,
                last_created=last_created,
                last_topic_id=last_topic_id,
                limit=limit,
            )
        else:
            offset = (max(page, 1) - 1) * limit
            use_cursor = False
            db_topics = await TopicCrud.get_all_with_offset_query(
                db,
                sort=sort,
                category=category,
                search=search,
                offset=offset,
                limit=limit,
            )
        return await TopicService._build_topic_main_read(
            db,
            topic_list=db_topics,
            user_id=user_id,
            use_cursor=use_cursor,
        )

    @staticmethod
    async def count_total(
        db: AsyncSession, *, category: str | None, search: str | None
    ) -> int:
        return await TopicCrud.count_all_with_filters(
            db, category=category, search=search
        )

    @staticmethod
    def is_topic_closed(expires_at: datetime | str | None) -> bool:
        if expires_at is None:
            return False
        if isinstance(expires_at, str):
            expires_at = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        return expires_at < datetime.now(timezone.utc)

    @staticmethod
    async def _load_topic(
        db: AsyncSession, redis: Redis, topic_id: int
    ) -> dict | Topic:
        try:
            cache_topic = await TopicCache.get_topic_cache(redis, topic_id=topic_id)
        except Exception as e:
            logger.warning("topic cache read failed topic_id=%s err=%s", topic_id, e)
            cache_topic = None

        if cache_topic is not None:
            # logger.debug("topic cache hit topic_id=%s", topic_id)
            return cache_topic

        # logger.debug("topic cache miss topic_id=%s → DB", topic_id)
        db_topic = await TopicCrud.get_by_id(db, topic_id=topic_id)
        if not db_topic:
            raise HTTPException(detail="토픽을 찾을 수 없습니다.", status_code=404)

        try:
            await TopicCache.store_topic_cache(redis, topic=db_topic)
        except Exception as e:
            logger.warning("topic cache set failed topic_id=%s err=%s", topic_id, e)

        return db_topic

    @staticmethod
    async def _load_like_count(db: AsyncSession, redis: Redis, topic_id: int) -> int:
        try:
            cache_like_count = await TopicCache.get_like_count_cache(
                redis, topic_id=topic_id
            )
        except Exception as e:
            logger.warning(
                "like_count cache read failed topic_id=%s err=%s", topic_id, e
            )
            cache_like_count = None

        if cache_like_count is not None:
            logger.debug("like_count cache hit topic_id=%s", topic_id)
            return cache_like_count

        logger.debug("like_count cache miss topic_id=%s → DB", topic_id)
        db_like_count = await LikeCrud.count_topic_likes(db, topic_id=topic_id)

        try:
            await TopicCache.store_like_count_cache(
                redis, topic_id=topic_id, like_count=db_like_count
            )
        except Exception as e:
            logger.warning(
                "like_count cache set failed topic_id=%s err=%s", topic_id, e
            )

        return db_like_count

    @staticmethod
    async def _load_vote_results(
        db: AsyncSession, redis: Redis, topic_id: int, vote_options: list[str]
    ) -> dict[int, int]:
        try:
            cache_vote_results = await TopicCache.get_vote_results_cache(
                redis, topic_id=topic_id
            )
        except Exception as e:
            logger.warning(
                "vote_results cache read failed topic_id=%s err=%s", topic_id, e
            )
            cache_vote_results = None

        if cache_vote_results is not None:
            # logger.debug("vote_results cache hit topic_id=%s", topic_id)
            return cache_vote_results

        # logger.debug("vote_results cache miss topic_id=%s → DB", topic_id)
        db_votes = await VoteCrud.get_votes_by_topic_id(db, topic_id=topic_id)
        vote_results = TopicService._build_vote_results(db_votes, len(vote_options))

        try:
            await TopicCache.store_vote_results_cache(
                redis, topic_id=topic_id, vote_results=vote_results
            )
        except Exception as e:
            logger.warning(
                "vote_results cache set failed topic_id=%s err=%s", topic_id, e
            )

        return vote_results

    @staticmethod
    def _build_vote_results(votes: dict[int, int], option_len: int) -> dict[int, int]:
        """투표 수가 0인 필드를 채움"""
        return {i: int(votes.get(i, 0)) for i in range(option_len)}

    @staticmethod
    async def _build_topic_read(
        db: AsyncSession,
        *,
        topic: Topic | dict,
        like_count: int = 0,
        vote_results: list[int] | None = None,
        user_id: int | None = None,
    ) -> TopicRead:
        if isinstance(topic, dict):
            topic_id = topic["topic_id"]
            title = topic["title"]
            description = topic["description"]
            category = topic["category"]
            created_at = topic["created_at"]
            expires_at = topic["expires_at"]
            vote_options = topic["vote_options"]
            _user_id = topic["user_id"]
        else:
            topic_id = topic.topic_id
            title = topic.title
            description = topic.description
            category = topic.category
            created_at = topic.created_at
            expires_at = topic.expires_at
            vote_options = topic.vote_options
            _user_id = topic.user_id

        is_closed = TopicService.is_topic_closed(expires_at)

        if vote_results is None:
            vote_results = {}

        total_vote = sum(int(v) for v in vote_results.values())

        result = TopicRead(
            topic_id=topic_id,
            title=title,
            description=description,
            vote_options=vote_options,
            category=category,
            user_id=_user_id,
            created_at=created_at,
            expires_at=expires_at,
            vote_results=vote_results,
            total_vote=total_vote,
            like_count=like_count,
            is_closed=is_closed,
        )

        if user_id is not None:
            vote = await VoteCrud.get_by_user_and_topic(
                db, user_id=user_id, topic_id=topic_id
            )
            result.has_voted = vote is not None
            result.user_vote_index = vote.vote_index if vote else None
            result.has_liked = await LikeCrud.has_user_liked_topic(
                db, topic_id=topic_id, user_id=user_id
            )
        return result

    @staticmethod
    async def _build_topic_main_read(
        db: AsyncSession,
        *,
        topic_list: list[Topic],
        user_id: int | None = None,
        use_cursor: bool = False,
    ) -> TopicListResponse:
        items = []
        for topic in topic_list:
            item = TopicMainRead(
                topic_id=topic.topic_id,
                created_at=topic.created_at,
                user_id=topic.user_id,
                title=topic.title,
                description=topic.description,
                category=topic.category,
                expires_at=topic.expires_at,
                is_closed=TopicService.is_topic_closed(topic.expires_at),
            )
            if user_id is not None:
                vote = await VoteCrud.get_by_user_and_topic(
                    db, user_id=user_id, topic_id=topic.topic_id
                )
                item.has_voted = vote is not None
            items.append(item)

        next_cursor = None
        if use_cursor and topic_list:
            last_topic = topic_list[-1]
            next_cursor = TopicCursor(
                last_created=last_topic.created_at, last_topic_id=last_topic.topic_id
            )
        return TopicListResponse(items=items, next_cursor=next_cursor)
