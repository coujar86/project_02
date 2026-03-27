from __future__ import annotations
from datetime import datetime
from sqlalchemy import UniqueConstraint, ForeignKey, Index, TIMESTAMP, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.models import Base


class Vote(Base):
    __tablename__ = "votes"

    vote_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", name="fk_votes_user_id"), nullable=False
    )
    topic_id: Mapped[int] = mapped_column(
        ForeignKey("topics.topic_id", name="fk_votes_topic_id"), nullable=False
    )
    vote_index: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )
    __table_args__ = (
        UniqueConstraint("user_id", "topic_id", name="uk_votes_user_topic"),
        Index("idx_votes_topic_created", "topic_id", "created_at"),
    )

    topic = relationship("Topic", back_populates="votes")
    user = relationship("User", back_populates="votes")


# UniqueConstraint 부분이 추가됨을 유의
