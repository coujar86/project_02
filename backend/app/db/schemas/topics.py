from datetime import datetime
from pydantic import ConfigDict, BaseModel, Field, field_validator


class TopicBase(BaseModel):
    title: str
    description: str
    category: str = "기타"
    vote_options: list[str] = Field(..., min_length=2, max_length=4)
    expires_at: datetime | None = None


class TopicCreate(TopicBase):
    pass


class TopicInDB(TopicBase):
    topic_id: int
    created_at: datetime
    user_id: int

    model_config = ConfigDict(from_attributes=True)


class TopicRead(TopicInDB):
    has_voted: bool = False
    user_vote_index: int | None = None
    vote_results: dict[int, int]
    total_vote: int = 0
    like_count: int = 0
    has_liked: bool = False
    is_closed: bool = False


class TopicMainRead(BaseModel):
    topic_id: int
    created_at: datetime
    user_id: int
    title: str
    description: str
    category: str = "기타"
    expires_at: datetime | None = None
    has_voted: bool = False
    is_closed: bool = False


class TopicCursor(BaseModel):
    last_created: datetime
    last_topic_id: int


class TopicListResponse(BaseModel):
    items: list[TopicMainRead]
    next_cursor: TopicCursor | None = None
