from datetime import datetime
from pydantic import ConfigDict, BaseModel


class ReplyBase(BaseModel):
    comment_id: int
    content: str


class ReplyCreate(ReplyBase):
    pass


class ReplyUpdate(BaseModel):
    content: str


class ReplyInDB(ReplyBase):
    reply_id: int
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReplyRead(ReplyInDB):
    username: str
    like_count: int = 0
    has_liked: bool = False
