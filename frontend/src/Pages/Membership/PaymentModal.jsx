import React from "react";
import { usePayment } from "../../hooks/usePayment";

const PaymentModal = ({ isOpen, onClose, selectedPlan }) => {
  const { requestPayment, paymentStatus, resetPaymentStatus } = usePayment();

  const handlePayment = async () => {
    const success = await requestPayment(selectedPlan);
    if (success) window.location.reload();
  };

  const handleClose = () => {
    resetPaymentStatus();
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-md w-full">
        <h2 className="text-2xl font-bold mb-4">멤버심 구독 결제</h2>

        <div className="mb-6">
          <div className="bg-gray-50 p-4 rounded-lg">
            <h3 className="font-semibold mb-2">{selectedPlan.title} 멤버심</h3>
            <p className="text-gray-600">구독 가격: {selectedPlan.price}</p>
          </div>
        </div>

        {paymentStatus.status === "FAILED" && (
          <div className="mb-4 p-4 bg-red-100 text-red-700 rounded">
            {paymentStatus.message}
          </div>
        )}

        {paymentStatus.status === "PAID" && (
          <div className="mb-4 p-4 bg-green-100 text-green-700 rounded">
            결제가 완료되었습니다.
          </div>
        )}

        <div className="flex justify-end gap-4">
          <button
            onClick={handleClose}
            className="px-4 py-2 text-gray-600 hover:text-gray-800"
          >
            취소
          </button>
          {paymentStatus.status === "IDLE" && (
            <button
              type="button"
              onClick={handlePayment}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
              disabled={selectedPlan.price === 0}
            >
              결제하기
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default PaymentModal;
