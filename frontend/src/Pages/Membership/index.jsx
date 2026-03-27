import React, { useState } from "react";
import { useAuth } from "../../hooks/useAuth";
import { memberships } from "../../constants/memberships";
import MembershipCard from "./MembershipCard";
import ComparisonTable from "./ComparisonTable";
import PaymentModal from "./PaymentModal";

const Membership = () => {
  const { user } = useAuth();
  const [isMoadlOpen, setIsModalOpen] = useState(false);
  const [selectedPlan, setSelectedPlan] = useState(null);

  const handleSubscribe = (title, price) => {
    setSelectedPlan({ title, price });
    setIsModalOpen(true);
  };

  return (
    <div className="container mx-auto, px-4 py-8">
      <h1 className="text-4xl font-bold text-center mb-4">멤버심 플랜</h1>
      {user?.membership_level && (
        <p className="text-center text-emerald-600 mb-4">
          현재 회원님의 멤버심 등급은{" "}
          <span className="font-bold">{user.membership_level}</span> 입니다
        </p>
      )}
      <p className="text-center text-gray-600 mb-12">
        당신에게 맞는 완벽한 플랜을 선택하세요
      </p>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
        {memberships.map((_, index) => (
          <MembershipCard
            key={index}
            index={index}
            onSubscribe={handleSubscribe}
            currentGrade={user?.membership_level || "bronze"}
          />
        ))}
      </div>

      <ComparisonTable />
      <PaymentModal
        isOpen={isMoadlOpen}
        onClose={() => setIsModalOpen(false)}
        selectedPlan={selectedPlan}
      />
    </div>
  );
};

export default Membership;
