from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Reply
from app.db.crud import UserCrud, ReplyCrud, LikeCrud
from app.db.schemas import ReplyRead, ReplyCreate, ReplyUpdate


class ReplyService:
    @staticmethod
    async def create(
        db: AsyncSession, *, user_id: int, reply_data: ReplyCreate
    ) -> ReplyRead:
        try:
            reply = await ReplyCrud.create(db, user_id=user_id, reply_data=reply_data)
            await db.commit()
            await db.refresh(reply)
            return await ReplyService._build_reply_read(
                db, user_id=user_id, reply=reply
            )
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    async def update_by_id(
        db: AsyncSession, *, user_id: int, reply_id: int, reply_data: ReplyUpdate
    ) -> ReplyRead:
        reply = await ReplyCrud.get_by_id(db, reply_id=reply_id)
        if not reply:
            raise HTTPException(detail="답글을 찾을 수 없습니다.", status_code=404)
        if reply.user_id != user_id:
            raise HTTPException(detail="잘못된 접근입니다.", status_code=403)
        try:
            updated_reply = await ReplyCrud.update_by_id(
                db, reply_id=reply_id, reply_data=reply_data
            )
            await db.commit()
            await db.refresh(updated_reply)
            return await ReplyService._build_reply_read(
                db, user_id=user_id, reply=updated_reply
            )
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    async def delete_by_id(
        db: AsyncSession, *, user_id: int, reply_id: int
    ) -> ReplyRead:
        reply = await ReplyCrud.get_by_id(db, reply_id=reply_id)
        if not reply:
            raise HTTPException(detail="답글을 찾을 수 없습니다.", status_code=404)
        if reply.user_id != user_id:
            raise HTTPException(detail="잘못된 접근입니다.", status_code=403)
        try:
            deleted = await ReplyCrud.delete_by_id(db, reply_id=reply_id)
            await db.commit()
            return await ReplyService._build_reply_read(
                db, user_id=user_id, reply=deleted
            )
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    async def get_all_by_comment_id(
        db: AsyncSession, *, user_id: int | None = None, comment_id: int
    ) -> list[ReplyRead]:
        replies = await ReplyCrud.get_all_by_comment_id(db, comment_id=comment_id)
        return [
            await ReplyService._build_reply_read(db, user_id=user_id, reply=r)
            for r in replies
        ]

    @staticmethod
    async def _build_reply_read(
        db: AsyncSession, *, user_id: int | None = None, reply: Reply
    ) -> ReplyRead:
        user = await UserCrud.get_by_id(db=db, user_id=reply.user_id)
        like_count = await LikeCrud.count_reply_likes(db, reply_id=reply.reply_id)
        has_liked = (
            await LikeCrud.has_user_liked_reply(
                db, reply_id=reply.reply_id, user_id=user_id
            )
            if user_id
            else False
        )

        return ReplyRead(
            reply_id=reply.reply_id,
            user_id=reply.user_id,
            comment_id=reply.comment_id,
            content=reply.content,
            created_at=reply.created_at,
            username=user.username,
            like_count=like_count,
            has_liked=has_liked,
        )
