from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Comment
from app.db.schemas import CommentCreate, CommentUpdate


class CommentCrud:
    @staticmethod
    async def get_by_id(db: AsyncSession, comment_id: int) -> Comment | None:
        return await db.get(Comment, comment_id)

    @staticmethod
    async def get_all_by_topic_id(db: AsyncSession, topic_id: int) -> list[Comment]:
        result = await db.execute(select(Comment).where(Comment.topic_id == topic_id))
        return result.scalars().all()

    @staticmethod
    async def create(
        db: AsyncSession, *, user_id: int, comment_data: CommentCreate
    ) -> Comment:
        comment = Comment(user_id=user_id, **comment_data.model_dump())
        db.add(comment)
        await db.flush()
        return comment

    @staticmethod
    async def delete_by_id(db: AsyncSession, comment_id: int) -> Comment | None:
        comment = await db.get(Comment, comment_id)
        if comment:
            await db.delete(comment)
            await db.flush()
        return comment

    @staticmethod
    async def update_by_id(
        db: AsyncSession, *, comment_id: int, comment_data: CommentUpdate
    ) -> Comment | None:
        comment = await db.get(Comment, comment_id)
        if comment:
            update_data = comment_data.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(comment, key, value)
            await db.flush()
        return comment
