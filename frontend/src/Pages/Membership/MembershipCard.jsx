import React from "react";
import { memberships } from "../../constants/memberships";

const MembershipCard = ({ index, onSubscribe, currentGrade }) => {
  const { title, color, price, topics, features } = memberships[index];

  return (
    <div
      className={`p-6 rounded-lg shadow-xl transition-transform hover:scale-105 ${color} max-w-sm w-full mx-auto flex flex-col h-full`}
    >
      <div className="flex-grow">
        <h3 className="text-2xl font-bold text-white mb-4">{title}</h3>
        <div className="bg-white/10 rounded-lg p-4 mb-4">
          <p className="text-3xl font-bold text-white">
            {price === 0 ? "무료" : `￦${price.toLocaleString()}`}
          </p>
          <p className="text-white/80">총</p>
        </div>
        <div className="text-white/90 mb-6">
          <p className="mb-2">토픽 생성: {topics}</p>
          {features.map((feature, i) => (
            <p key={i} className="mb-1 flex items-center">
              <svg
                className="w-4 h-4 mr-2"
                fill="currentColor"
                viewBox="0 0 20 20"
              >
                <path
                  fillRule="evenodd"
                  d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                  clipRule="evenodd"
                />
              </svg>
              {feature}
            </p>
          ))}
        </div>
      </div>

      {currentGrade?.toLowerCase() === title.toLowerCase() ? (
        <button
          disabled
          className="w-full py-2 bg-gray-300 text-gray-600 rounded-lg font-semibold cursor-not-allowed"
        >
          현재 구독 중
        </button>
      ) : (
        <button
          onClick={() => onSubscribe(title, price)}
          className="w-full py-2 px-4 bg-white text-gray-900 rounded-lg font-semibold hover:bg-white/90 transition-colors mt-auto"
        >
          구독하기
        </button>
      )}
    </div>
  );
};

export default MembershipCard;
