from __future__ import annotations
from datetime import datetime
from sqlalchemy import ForeignKey, String, TIMESTAMP, Index, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.models import Base


class Comment(Base):
    __tablename__ = "comments"

    comment_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", name="fk_comments_user_id"), nullable=False
    )
    topic_id: Mapped[int] = mapped_column(
        ForeignKey("topics.topic_id", name="fk_comments_topic_id"), nullable=False
    )
    content: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )

    __table_args__ = (Index("idx_comments_topic_created", "topic_id", "created_at"),)

    topic = relationship("Topic", back_populates="comments")
    user = relationship("User", back_populates="comments")
    replies = relationship(
        "Reply", back_populates="comment", cascade="all, delete-orphan"
    )
    likes = relationship(
        "CommentLike", back_populates="comment", cascade="all, delete-orphan"
    )
