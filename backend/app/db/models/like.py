from __future__ import annotations
from datetime import datetime
from sqlalchemy import UniqueConstraint, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.models import Base


class TopicLike(Base):
    __tablename__ = "topic_likes"

    like_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", name="fk_topic_likes_user_id"), nullable=False
    )
    topic_id: Mapped[int] = mapped_column(
        ForeignKey("topics.topic_id", name="fk_topic_likes_topic_id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("topic_id", "user_id", name="uk_topic_likes_topic_user"),
    )
    topic = relationship("Topic", back_populates="likes")
    user = relationship("User", back_populates="topic_likes")


class CommentLike(Base):
    __tablename__ = "comment_likes"

    like_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", name="fk_comment_likes_user_id"), nullable=False
    )
    comment_id: Mapped[int] = mapped_column(
        ForeignKey("comments.comment_id", name="fk_comment_likes_comment_id"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("comment_id", "user_id", name="uk_comment_likes_comment_user"),
    )
    comment = relationship("Comment", back_populates="likes")
    user = relationship("User", back_populates="comment_likes")


class ReplyLike(Base):
    __tablename__ = "reply_likes"

    like_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", name="fk_reply_likes_user_id"), nullable=False
    )
    reply_id: Mapped[int] = mapped_column(
        ForeignKey("replies.reply_id", name="fk_reply_likes_reply_id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("reply_id", "user_id", name="uk_reply_likes_reply_user"),
    )
    reply = relationship("Reply", back_populates="likes")
    user = relationship("User", back_populates="reply_likes")
