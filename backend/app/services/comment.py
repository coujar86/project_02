from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Comment
from app.db.crud import CommentCrud, UserCrud, LikeCrud
from app.db.schemas import CommentRead, CommentCreate, CommentUpdate
from app.services.reply import ReplyService


class CommentService:
    @staticmethod
    async def create(
        db: AsyncSession, *, user_id: int, comment_data: CommentCreate
    ) -> CommentRead:
        try:
            comment = await CommentCrud.create(
                db, user_id=user_id, comment_data=comment_data
            )
            await db.commit()
            await db.refresh(comment)
            return await CommentService._build_comment_read(
                db, user_id=user_id, comment=comment
            )
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    async def update_by_id(
        db: AsyncSession, *, user_id: int, comment_id: int, comment_data: CommentUpdate
    ) -> CommentRead:
        comment = await CommentCrud.get_by_id(db, comment_id=comment_id)
        if not comment:
            raise HTTPException(detail="댓글을 찾을 수 없습니다.", status_code=404)
        if comment.user_id != user_id:
            raise HTTPException(detail="잘못된 접근입니다.", status_code=403)
        try:
            updated_comment = await CommentCrud.update_by_id(
                db, comment_id=comment_id, comment_data=comment_data
            )
            await db.commit()
            await db.refresh(updated_comment)
            return await CommentService._build_comment_read(
                db, user_id=user_id, comment=updated_comment
            )
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    async def delete_by_id(
        db: AsyncSession, *, user_id: int, comment_id: int
    ) -> CommentRead:
        comment = await CommentCrud.get_by_id(db, comment_id=comment_id)
        if not comment:
            raise HTTPException(detail="댓글을 찾을 수 없습니다.", status_code=404)
        if comment.user_id != user_id:
            raise HTTPException(detail="잘못된 접근입니다.", status_code=403)
        try:
            deleted = await CommentCrud.delete_by_id(db, comment_id=comment_id)
            await db.commit()
            return await CommentService._build_comment_read(
                db, user_id=user_id, comment=deleted
            )
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    async def get_all_by_topic_id(
        db: AsyncSession, *, user_id: int | None = None, topic_id: int
    ) -> list[CommentRead]:
        comments = await CommentCrud.get_all_by_topic_id(db, topic_id=topic_id)
        return [
            await CommentService._build_comment_read(
                db, user_id=user_id, comment=comment
            )
            for comment in comments
        ]

    @staticmethod
    async def _build_comment_read(
        db: AsyncSession, *, user_id: int | None = None, comment: Comment
    ) -> CommentRead:
        user = await UserCrud.get_by_id(db=db, user_id=comment.user_id)
        replies = await ReplyService.get_all_by_comment_id(
            db, user_id=user_id, comment_id=comment.comment_id
        )
        like_count = await LikeCrud.count_comment_likes(
            db, comment_id=comment.comment_id
        )
        has_liked = (
            await LikeCrud.has_user_liked_comment(
                db, comment_id=comment.comment_id, user_id=user_id
            )
            if user_id
            else False
        )

        return CommentRead(
            comment_id=comment.comment_id,
            user_id=comment.user_id,
            topic_id=comment.topic_id,
            content=comment.content,
            created_at=comment.created_at,
            username=user.username,
            replies=replies,
            like_count=like_count,
            has_liked=has_liked,
        )
