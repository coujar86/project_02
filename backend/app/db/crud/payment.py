from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Payment
from app.db.schemas import PaymentCreate, PaymentRead, PaymentUpdate


class PaymentCrud:
    @staticmethod
    async def get_by_merchant_uid(
        db: AsyncSession, merchant_uid: str
    ) -> Payment | None:
        result = await db.execute(
            select(Payment).where(Payment.merchant_uid == merchant_uid)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def create(
        db: AsyncSession,
        payment_data: PaymentCreate,
    ) -> Payment:
        db_payment = Payment(**payment_data.model_dump())
        db.add(db_payment)
        await db.flush()
        return db_payment

    # unused
    @staticmethod
    async def update_status_by_merchant_uid(
        db: AsyncSession, merchant_uid: str, payment_status: str
    ) -> Payment | None:
        db_payment = await PaymentCrud.get_by_merchant_uid(
            db, merchant_uid=merchant_uid
        )
        if db_payment:
            db_payment.status = payment_status
            await db.flush()
        return db_payment

    @staticmethod
    async def get_all_by_user_id(db: AsyncSession, user_id: int) -> list[Payment]:
        result = await db.execute(
            select(Payment)
            .where(Payment.user_id == user_id)
            .order_by(Payment.created_at.desc())
        )
        return result.scalars().all()
