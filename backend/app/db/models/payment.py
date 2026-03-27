from __future__ import annotations
from datetime import datetime
from sqlalchemy import UniqueConstraint, ForeignKey, TIMESTAMP, String, text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.models import Base


class Payment(Base):
    __tablename__ = "payments"

    payment_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", name="fk_payments_user_id"), nullable=False
    )
    merchant_uid: Mapped[str] = mapped_column(String(100), nullable=False)
    amount: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(
        String(50), server_default=text("'PENDING'"), nullable=False
    )
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    payment_method: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now(), nullable=False
    )
    __table_args__ = (
        UniqueConstraint("merchant_uid", name="uk_payments_merchant_uid"),
    )

    user = relationship("User", back_populates="payments")
