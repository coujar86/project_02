from collections import defaultdict
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Comment, Reply
from app.db.crud.tmp_crud import TmpCrud
from app.db.schemas import ReplyRead
from app.db.schemas.comments import (
    CommentRead,
    CommentPageItem,
    ReplyPageItem,
    DiscussionPageResponse,
)

DEFAULT_PAGE_SIZE = 10


class TopicDiscussionService:

    @staticmethod
    def _to_reply_read(reply: Reply) -> ReplyRead:
        return ReplyRead(
            reply_id=reply.reply_id,
            user_id=reply.user_id,
            comment_id=reply.comment_id,
            content=reply.content,
            created_at=reply.created_at,
            username=getattr(reply, "username", ""),
            like_count=getattr(reply, "like_count", 0),
            has_liked=getattr(reply, "has_liked", False),
        )

    @staticmethod
    def _to_comment_read(
        comment: Comment,
        replies: list[ReplyRead],
    ) -> CommentRead:
        return CommentRead(
            comment_id=comment.comment_id,
            user_id=comment.user_id,
            topic_id=comment.topic_id,
            content=comment.content,
            created_at=comment.created_at,
            username=getattr(comment, "username", ""),
            replies=replies,
            like_count=getattr(comment, "like_count", 0),
            has_liked=getattr(comment, "has_liked", False),
        )

    @staticmethod
    async def get_flat_page(
        db: AsyncSession,
        *,
        topic_id: int,
        page: int = 1,
        user_id: int | None = None,
        size: int = DEFAULT_PAGE_SIZE,
    ) -> DiscussionPageResponse:
        """토픽의 댓글·대댓글을 flat 리스트로 만든 뒤 요청한 페이지만 잘라 반환."""
        page = max(1, page)
        size = max(1, size)

        comments = await TmpCrud.get_comments_by_topic_id(
            db,
            topic_id=topic_id,
            user_id=user_id,
        )
        comment_ids = [comment.comment_id for comment in comments]

        replies: list[Reply] = []
        if comment_ids:
            replies = await TmpCrud.get_replies_by_comment_ids(
                db,
                comment_ids=comment_ids,
                user_id=user_id,
            )

        replies_by_comment_id: dict[int, list[ReplyRead]] = defaultdict(list)
        for reply in replies:
            replies_by_comment_id[reply.comment_id].append(
                TopicDiscussionService._to_reply_read(reply)
            )

        flat_items: list[CommentPageItem | ReplyPageItem] = []
        for comment in comments:
            reply_reads = replies_by_comment_id.get(comment.comment_id, [])
            comment_read = TopicDiscussionService._to_comment_read(comment, [])
            flat_items.append(CommentPageItem(data=comment_read))

            for reply_read in reply_reads:
                flat_items.append(ReplyPageItem(data=reply_read))

        total_items = len(flat_items)
        total_pages = max(1, (total_items + size - 1) // size)
        start = (page - 1) * size
        end = start + size
        page_items = flat_items[start:end]

        return DiscussionPageResponse(
            topic_id=topic_id,
            page=page,
            size=size,
            total_items=total_items,
            total_pages=total_pages,
            has_next=page < total_pages,
            items=page_items,
        )
