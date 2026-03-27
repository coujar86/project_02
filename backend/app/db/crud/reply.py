from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Reply
from app.db.schemas import ReplyCreate, ReplyUpdate


class ReplyCrud:
    @staticmethod
    async def get_by_id(db: AsyncSession, reply_id: int) -> Reply | None:
        return await db.get(Reply, reply_id)

    @staticmethod
    async def get_all_by_comment_id(db: AsyncSession, comment_id: int) -> list[Reply]:
        result = await db.execute(select(Reply).where(Reply.comment_id == comment_id))
        return result.scalars().all()

    @staticmethod
    async def create(
        db: AsyncSession, *, user_id: int, reply_data: ReplyCreate
    ) -> Reply:
        reply = Reply(user_id=user_id, **reply_data.model_dump())
        db.add(reply)
        await db.flush()
        return reply

    @staticmethod
    async def delete_by_id(db: AsyncSession, reply_id: int) -> Reply | None:
        reply = await db.get(Reply, reply_id)
        if reply:
            await db.delete(reply)
            await db.flush()
        return reply

    @staticmethod
    async def update_by_id(
        db: AsyncSession, *, reply_id: int, reply_data: ReplyUpdate
    ) -> Reply | None:
        reply = await db.get(Reply, reply_id)
        if reply:
            update_data = reply_data.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(reply, key, value)
            await db.flush()
        return reply
