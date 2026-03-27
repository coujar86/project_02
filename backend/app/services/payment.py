from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.crud import UserCrud, PaymentCrud
from app.db.schemas import UserUpdate, PaymentCreate
from app.core.portone_client import PortOneClient
from app.core.membership_manager import MembershipManager


class PaymentService:
    @staticmethod
    async def sync_payment(db: AsyncSession, *, user_id: int, merchant_uid: str):
        actual_payment = PortOneClient.get_payment(merchant_uid)
        details = PortOneClient.extract_payment_details(actual_payment)

        if details["amount"] <= 0:
            raise HTTPException(detail="유효하지 않은 결제금액입니다.", status_code=400)
        try:
            payment = await PaymentCrud.get_by_merchant_uid(
                db, merchant_uid=merchant_uid
            )
            if payment:
                return payment

            payment = await PaymentCrud.create(
                db,
                PaymentCreate(
                    user_id=user_id,
                    merchant_uid=merchant_uid,
                    amount=details["amount"],
                    status="paid",
                    product_name=details["product_name"],
                    payment_method=details["payment_method"],
                ),
            )

            membership_level = await MembershipManager.product_name_to_membership_level(
                details["product_name"]
            )
            await UserCrud.update_by_id(
                db, user_id=user_id, user=UserUpdate(membership_level=membership_level)
            )

            await db.commit()
            await db.refresh(payment)
            return payment

        except Exception as e:
            await db.rollback()
            raise HTTPException(detail="결제 동기화 중 오류", status_code=500)

    @staticmethod
    async def get_all_by_user_id(db: AsyncSession, user_id: int):
        return await PaymentCrud.get_all_by_user_id(db, user_id=user_id)
