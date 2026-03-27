from __future__ import annotations
from datetime import datetime
from sqlalchemy import UniqueConstraint, TIMESTAMP, String, Enum, text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.models import Base


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    membership_level: Mapped[str] = mapped_column(
        Enum("bronze", "silver", "gold", "vip", name="membership_levels"),
        server_default=text("'bronze'"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("username", name="uk_users_username"),
        UniqueConstraint("email", name="uk_users_email"),
    )

    topics = relationship("Topic", back_populates="user", cascade="all, delete-orphan")
    votes = relationship("Vote", back_populates="user", cascade="all, delete-orphan")
    comments = relationship(
        "Comment", back_populates="user", cascade="all, delete-orphan"
    )
    replies = relationship("Reply", back_populates="user", cascade="all, delete-orphan")
    topic_likes = relationship(
        "TopicLike", back_populates="user", cascade="all, delete-orphan"
    )
    comment_likes = relationship(
        "CommentLike", back_populates="user", cascade="all, delete-orphan"
    )
    reply_likes = relationship(
        "ReplyLike", back_populates="user", cascade="all, delete-orphan"
    )

    payments = relationship(
        "Payment", back_populates="user", cascade="all, delete-orphan"
    )
