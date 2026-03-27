from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth.dependencies import get_user_id
from app.db.database import get_db
from app.db.schemas import PaymentRead
from app.services.payment import PaymentService


router = APIRouter(prefix="/payments", tags=["Payment"])


@router.post("/{payment_id}", response_model=PaymentRead)
async def sync_payment(
    payment_id: str,
    user_id: int = Depends(get_user_id),
    db: AsyncSession = Depends(get_db),
):
    payment = await PaymentService.sync_payment(
        db, user_id=user_id, merchant_uid=payment_id
    )
    if not payment:
        raise HTTPException(detail="결제 동기화 오류", status_code=400)
    return payment
