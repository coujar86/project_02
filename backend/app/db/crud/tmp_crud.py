from sqlalchemy import case, func, literal, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Comment, Reply, User, CommentLike, ReplyLike


class TmpCrud:
    @staticmethod
    async def get_comments_by_topic_id(
        db: AsyncSession,
        *,
        topic_id: int,
        user_id: int | None = None,
    ) -> list[Comment]:
        has_liked_expr = (
            func.max(case((CommentLike.user_id == user_id, 1), else_=0))
            if user_id is not None
            else literal(0)
        ).label("has_liked")

        result = await db.execute(
            select(
                Comment,
                User.username.label("username"),
                func.count(CommentLike.like_id).label("like_count"),
                has_liked_expr,
            )
            .join(User, User.user_id == Comment.user_id)
            .outerjoin(CommentLike, CommentLike.comment_id == Comment.comment_id)
            .where(Comment.topic_id == topic_id)
            .group_by(
                Comment.comment_id,
                Comment.user_id,
                Comment.topic_id,
                Comment.content,
                Comment.created_at,
                User.username,
            )
            .order_by(Comment.created_at.desc(), Comment.comment_id.desc())
        )

        rows = result.all()
        comments: list[Comment] = []
        for comment, username, like_count, has_liked in rows:
            comment.username = username
            comment.like_count = like_count
            comment.has_liked = bool(has_liked)
            comments.append(comment)
        return comments

    @staticmethod
    async def get_replies_by_comment_ids(
        db: AsyncSession,
        *,
        comment_ids: list[int],
        user_id: int | None = None,
    ) -> list[Reply]:
        if not comment_ids:
            return []

        has_liked_expr = (
            func.max(case((ReplyLike.user_id == user_id, 1), else_=0))
            if user_id is not None
            else literal(0)
        ).label("has_liked")

        result = await db.execute(
            select(
                Reply,
                User.username.label("username"),
                func.count(ReplyLike.like_id).label("like_count"),
                has_liked_expr,
            )
            .join(User, User.user_id == Reply.user_id)
            .outerjoin(ReplyLike, ReplyLike.reply_id == Reply.reply_id)
            .where(Reply.comment_id.in_(comment_ids))
            .group_by(
                Reply.reply_id,
                Reply.user_id,
                Reply.comment_id,
                Reply.content,
                Reply.created_at,
                User.username,
            )
            .order_by(
                Reply.comment_id.asc(),
                Reply.created_at.asc(),
                Reply.reply_id.asc(),
            )
        )

        rows = result.all()
        replies: list[Reply] = []
        for reply, username, like_count, has_liked in rows:
            reply.username = username
            reply.like_count = like_count
            reply.has_liked = bool(has_liked)
            replies.append(reply)
        return replies
