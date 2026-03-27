import { useState } from "react";
import PortOne from "@portone/browser-sdk/v2";
import api from "../utils/api";
import {
  showErrorAlert,
  showSuccessAlert,
  handleAuthError,
} from "../utils/alertUtils";
import { useAuth } from "./useAuth";

function randomId() {
  return Array.from(crypto.getRandomValues(new Uint32Array(2)))
    .map((word) => word.toString(16).padStart(8, "0"))
    .join("");
}

export const usePayment = () => {
  const { user } = useAuth();
  const [paymentStatus, setPaymentStatus] = useState({
    status: "IDLE",
    message: null,
  });

  const resetPaymentStatus = () => {
    setPaymentStatus({ status: "IDLE", message: null });
  };

  const requestPayment = async (selectedPlan) => {
    try {
      setPaymentStatus({ status: "PENDING", message: null });

      const paymentId = randomId();

      const payment = await PortOne.requestPayment({
        storeId: import.meta.env.VITE_STORE_ID,
        channelKey: import.meta.env.VITE_CHANNEL_KEY,
        paymentId,
        orderName: `${selectedPlan.title} Membership Subscription`,
        totalAmount: selectedPlan.price,
        currency: "KRW",
        payMethod: "CARD",
        customer: {
          fullName: user?.name || "Subscriber",
          email: user?.email || "subscriber@example.com",
          phoneNumber: user?.phone || "01000000000",
        },
        customData: {
          membershipGrade: selectedPlan.title,
        },
      }).catch(() => {
        throw new Error("포트원 결제 요청 중 오류가 발생했습니다.");
      });

      if (payment.code != null) {
        const message = `결제 실패: ${
          payment.message || "알 수 없는 오류가 발생했습니다."
        }`;
        setPaymentStatus({ status: "FAILED", message });
        showErrorAlert({ response: { data: { detail: message } } });
        return false;
      }

      const response = await api.post(`/payments/${payment.paymentId}`);

      if (response.status === 200 && response.data?.status?.toUpperCase() === "PAID") {
        setPaymentStatus({ status: "PAID", message: null });
        showSuccessAlert("결제가 완료되었습니다. 페이지를 새로고침합니다.");
        return true;
      }

      setPaymentStatus({ status: "FAILED", message: "결제 상태 확인 실패" });
      return false;
    } catch (error) {
      if (await handleAuthError(error)) return false;
      const message = `결제 실패: ${
        error.message || "알 수 없는 오류가 발생했습니다."
      }`;
      setPaymentStatus({ status: "FAILED", message });
      showErrorAlert(error, message);
      return false;
    }
  };

  return {
    paymentStatus,
    requestPayment,
    resetPaymentStatus,
  };
};
