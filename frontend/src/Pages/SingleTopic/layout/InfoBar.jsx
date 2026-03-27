import React from "react";
import { FaRegCalendarAlt, FaTimesCircle, FaClock } from "react-icons/fa";

const InfoBar = ({ createdAt, totalVotes, expiresAt, isClosed }) => {
  const formatDate = (dateString) => {
    if (!dateString) return "기한 없음";

    return new Date(dateString).toLocaleString("ko-KR", {
      year: "numeric",
      month: "long",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };
  return (
    <>
      <div className="flex items-center text-gray-500 text-sm mt-6">
        <FaRegCalendarAlt className="w-5 h-5 mr-2" />
        <span>생성일: {formatDate(createdAt)}</span>
      </div>

      <div className={`flex items-center text-sm mt-2 font-semibold ${isClosed ? "text-red-600" : "text-emerald-600"}`}>
        {isClosed ? (<FaTimesCircle className="w-5 h-5 mr-2" />) : (<FaClock className="w-5 h-5 mr-2" />)}
        <span className="mr-1">{isClosed ? "마감됨" : "마감 예정일"}:</span>
        <span className="font-bold">{expiresAt ? formatDate(expiresAt) : "기한 없음 (무제한)"}</span>
      </div>

      <div className="text-gray-600 text-lg flex items-center space-x-1 mt-2">
        <span className="font-semibold">총 투표 수:</span>
        <span className="font-bold text-emerald-600">{totalVotes}</span>
      </div>
    </>
  );
};

export default InfoBar;
