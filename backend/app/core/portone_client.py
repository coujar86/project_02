import json
import portone_server_sdk as portone
from fastapi import HTTPException
from app.core.config import get_settings


settings = get_settings()

_MERCHANT_UID_HELP = (
    "결제정보를 가져올 수 없습니다. "
    "URL에는 결제 성공 시 PG/아임포트에서 받은 imp_uid(결제 거래 ID)를 넣어 주세요. "
    "주문번호(merchant_uid)로는 조회되지 않는 경우, 결제 요청 시 orderName을 주문번호와 동일하게 설정하면 조회할 수 있습니다."
)


def _raise_payment_not_found(merchant_uid: str) -> None:
    raise HTTPException(detail=_MERCHANT_UID_HELP, status_code=400)


class PortOneClient:
    client = portone.PaymentClient(secret=settings.v2_api_secret)

    @classmethod
    def get_payment(cls, payment_id: str) -> portone.payment.PaidPayment:
        """결제 단건 조회. payment_id는 PortOne 결제 ID(imp_uid) 또는 가맹점 주문번호(merchant_uid) 모두 가능."""
        try:
            payment = cls.client.get_payment(payment_id=payment_id)
            if not isinstance(payment, portone.payment.PaidPayment):
                raise ValueError("유효하지 않은 결제정보입니다.")
            return payment
        except portone.payment.GetPaymentError:
            return cls._get_payment_by_merchant_uid(payment_id)

    @classmethod
    def _get_payment_by_merchant_uid(
        cls, merchant_uid: str
    ) -> portone.payment.PaidPayment:
        """가맹점 주문번호(merchant_uid)로 결제 조회. PortOne API는 주문번호를 ORDER_NAME으로 검색."""
        try:
            response = cls.client.get_payments(
                filter=portone.payment.PaymentFilterInput(
                    text_search=[
                        portone.payment.PaymentTextSearch(
                            field="ORDER_NAME", value=merchant_uid
                        )
                    ],
                    status=["PAID"],
                ),
                page=portone.common.PageInput(number=0, size=1),
            )
        except portone.payment.GetPaymentsError:
            _raise_payment_not_found(merchant_uid)
        except Exception:
            _raise_payment_not_found(merchant_uid)
        if not response.items:
            _raise_payment_not_found(merchant_uid)
        payment = response.items[0]
        if not isinstance(payment, portone.payment.PaidPayment):
            raise HTTPException(detail="결제가 완료된 건이 아닙니다.", status_code=400)
        return payment

    @classmethod
    def extract_payment_details(cls, payment: portone.payment.PaidPayment) -> dict:
        try:
            pg_response = json.loads(payment.pg_response)
        except json.JSONDecodeError:
            raise HTTPException(detail="결제응답이 올바르지 않습니다.", status_code=400)

        amount = payment.amount.paid if payment.amount else 0
        product_name = (
            pg_response.get("product_name") or pg_response.get("goodName") or "상품"
        )
        payment_method = pg_response.get("payMethod") or "알 수 없음"

        if payment_method == "Card":
            card_name = pg_response.get("P_FN_NM")
            card_number = pg_response.get("CARD_Num")
            if card_name:
                payment_method = card_name
            elif card_number and len(str(card_number)) >= 6:
                payment_method = f"카드 ({str(card_number)[:6]}*****)"

        return {
            "amount": amount,
            "product_name": product_name,
            "payment_method": payment_method,
        }
