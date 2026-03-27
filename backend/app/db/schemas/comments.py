from datetime import datetime
from typing import Literal
from pydantic import ConfigDict, BaseModel, Field
from app.db.schemas import ReplyRead


class CommentBase(BaseModel):
    topic_id: int
    content: str


class CommentCreate(CommentBase):
    pass


class CommentUpdate(BaseModel):
    content: str


class CommentInDB(CommentBase):
    comment_id: int
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CommentRead(CommentInDB):
    username: str
    replies: list[ReplyRead] = Field(default_factory=list)
    like_count: int = 0
    has_liked: bool = False


class CommentPageItem(BaseModel):
    item_type: Literal["comment"] = "comment"
    data: CommentRead


class ReplyPageItem(BaseModel):
    item_type: Literal["reply"] = "reply"
    data: ReplyRead


class DiscussionPageResponse(BaseModel):
    topic_id: int
    page: int
    size: int
    total_items: int
    total_pages: int
    has_next: bool
    items: list[CommentPageItem | ReplyPageItem] = Field(default_factory=list)
