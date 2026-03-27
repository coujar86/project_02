from datetime import datetime
from fastapi import APIRouter, Depends, Query
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth.dependencies import get_user_id, get_user_id_optional
from app.db.database import get_db, get_redis
from app.db.schemas import TopicCreate, TopicRead, TopicListResponse
from app.services.topic import TopicService


router = APIRouter(prefix="/topics", tags=["Topic"])


@router.post("", response_model=TopicRead)
async def create_topic(
    topic_data: TopicCreate,
    user_id: int = Depends(get_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await TopicService.create(db, user_id=user_id, topic_data=topic_data)


@router.get("", response_model=TopicListResponse)
async def list_topics(
    category: str | None = Query(None),
    search: str | None = Query(None, min_length=1),
    sort: str = Query("created_at", enum=["created_at", "like_count", "vote_count"]),
    last_created: datetime | None = Query(None),
    last_topic_id: int | None = Query(None, ge=1),
    page: int = Query(1, ge=1),
    limit: int = Query(4, ge=1, le=50),
    user_id: int | None = Depends(get_user_id_optional),
    db: AsyncSession = Depends(get_db),
):
    return await TopicService.get_all(
        db,
        user_id=user_id,
        category=category,
        search=search,
        sort=sort,
        last_created=last_created,
        last_topic_id=last_topic_id,
        page=page,
        limit=limit,
    )


@router.get("/count", response_model=int)
async def count_topics(
    search: str | None = Query(None, min_length=1),
    category: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    return await TopicService.count_total(db, category=category, search=search)


@router.get("/{topic_id}", response_model=TopicRead)
async def get_topic_detail(
    topic_id: int,
    user_id: int | None = Depends(get_user_id_optional),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    db_topic = await TopicService.get_by_id(
        db, redis, topic_id=topic_id, user_id=user_id
    )
    return db_topic
