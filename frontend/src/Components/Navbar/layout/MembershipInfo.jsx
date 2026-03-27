import React from "react";

const MembershipInfo = ({ membership, postLimit, postCount }) => {
  return (
    <div className="flex items-center mt-3 mx-4 bg-white rounded-lg p-2 shadow-md">
      <div className="w-full">
        <div className="flex justify-between text-xs font-medium mb-1">
          <span className="text-gray-700">작성한 토픽</span>
          <span className="text-emerald-600 font-bold">
            {postCount}/{postLimit}
          </span>
        </div>
        <div className="h-4 bg-gray-200 rounded-full overflow-hidden">
          <div
            className="h-full bg-emerald-500 rounded-full"
            style={{
              width: `${postLimit > 0 ? (postCount / postLimit) * 100 : 0}%`
            }}
          />
        </div>
        <div className="flex justify-between text-xs text-gray-500 mt-1">
          <span>현재 {membership || "bronze"} 등급</span>
          <span>{postLimit - postCount}개 남음</span>
        </div>
      </div>
    </div>
  );
};

export default MembershipInfo;
