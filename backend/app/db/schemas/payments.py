from datetime import datetime
from pydantic import ConfigDict, BaseModel


class PaymentBase(BaseModel):
    user_id: int
    merchant_uid: str
    amount: int
    product_name: str
    payment_method: str


class PaymentCreate(PaymentBase):
    status: str = "PENDING"


class PaymentUpdate(BaseModel):
    status: str | None = None


class PaymentInDB(PaymentBase):
    payment_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaymentRead(PaymentInDB):
    pass
