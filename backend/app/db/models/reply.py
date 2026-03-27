from __future__ import annotations
from datetime import datetime
from sqlalchemy import ForeignKey, Index, TIMESTAMP, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.models import Base


class Reply(Base):
    __tablename__ = "replies"

    reply_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", name="fk_replies_user_id"), nullable=False
    )
    comment_id: Mapped[int] = mapped_column(
        ForeignKey("comments.comment_id", name="fk_replies_comment_id"), nullable=False
    )
    content: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )

    __table_args__ = (Index("idx_replies_comment_created", "comment_id", "created_at"),)

    comment = relationship("Comment", back_populates="replies")
    user = relationship("User", back_populates="replies")
    likes = relationship(
        "ReplyLike", back_populates="reply", cascade="all, delete-orphan"
    )
