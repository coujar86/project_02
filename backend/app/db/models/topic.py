from __future__ import annotations
from datetime import datetime
from sqlalchemy import ForeignKey, Index, TIMESTAMP, String, JSON, text, desc, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.models import Base


class Topic(Base):
    __tablename__ = "topics"

    topic_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=False)
    vote_options: Mapped[dict] = mapped_column(JSON, nullable=False)
    category: Mapped[str] = mapped_column(
        String(255), nullable=False, server_default=text("'기타'")
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", name="fk_topics_user_id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )
    expires_at: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)

    __table_args__ = (
        Index("idx_topics_created_topic", desc("created_at"), desc("topic_id")),
        Index(
            "idx_topics_category_created_topic",
            "category",
            desc("created_at"),
            desc("topic_id"),
        ),
    )

    user = relationship("User", back_populates="topics")
    votes = relationship("Vote", back_populates="topic", cascade="all, delete-orphan")
    comments = relationship(
        "Comment", back_populates="topic", cascade="all, delete-orphan"
    )
    likes = relationship(
        "TopicLike", back_populates="topic", cascade="all, delete-orphan"
    )
