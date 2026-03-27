from fastapi import APIRouter, Depends, Query
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth.dependencies import get_user_id
from app.db.database import get_db, get_redis
from app.db.schemas import VoteCreate, VoteRead
from app.services.vote import VoteService


router = APIRouter(prefix="/votes", tags=["Vote"])


@router.post("", response_model=VoteRead)
async def vote_on_topic(
    vote_data: VoteCreate,
    user_id: int = Depends(get_user_id),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    return await VoteService.create(db, redis, user_id=user_id, vote_data=vote_data)


@router.get("/me", response_model=list[VoteRead])
async def get_my_votes(
    user_id: int = Depends(get_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await VoteService.get_all_by_user_id(db, user_id)


@router.get("/topic/{topic_id}")
async def get_vote_stats(
    topic_id: int,
    time_range: str = Query("24h"),
    interval: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    return await VoteService.get_statistics(
        db, topic_id=topic_id, time_range=time_range, interval=interval
    )
