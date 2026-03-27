from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth.dependencies import get_user_id, get_user_id_optional
from app.db.database import get_db
from app.db.schemas import CommentCreate, CommentUpdate, CommentRead
from app.services.comment import CommentService
from app.services.topic_discussion import TopicDiscussionService


router = APIRouter(prefix="/comments", tags=["Comment"])


@router.post("", response_model=CommentRead)
async def create_comment(
    comment_data: CommentCreate,
    user_id: int = Depends(get_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await CommentService.create(db, user_id=user_id, comment_data=comment_data)


@router.put("/{comment_id}", response_model=CommentRead)
async def update_comment(
    comment_id: int,
    comment_data: CommentUpdate,
    user_id: int = Depends(get_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await CommentService.update_by_id(
        db, user_id=user_id, comment_id=comment_id, comment_data=comment_data
    )


@router.delete("/{comment_id}", response_model=CommentRead)
async def delete_comment(
    comment_id: int,
    user_id: int = Depends(get_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await CommentService.delete_by_id(db, user_id=user_id, comment_id=comment_id)


# @router.get("/by-topic/{topic_id}", response_model=list[CommentRead])
# async def get_comments_by_topic(
#     topic_id: int,
#     user_id: int | None = Depends(get_user_id_optional),
#     db: AsyncSession = Depends(get_db),
# ):
#     return await CommentService.get_all_by_topic_id(
#         db, user_id=user_id, topic_id=topic_id
#     )


@router.get("/by-topic/{topic_id}")
async def get_comments_by_topic(
    topic_id: int = Path(..., ge=1),
    page: int = Query(1, ge=1),
    user_id: int | None = Depends(get_user_id_optional),
    db: AsyncSession = Depends(get_db),
):
    return await TopicDiscussionService.get_flat_page(
        db,
        topic_id=topic_id,
        user_id=user_id,
        page=page,
    )
