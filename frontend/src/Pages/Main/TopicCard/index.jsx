import React, { memo, useMemo } from "react";
import { Link } from "react-router-dom";

const TopicCard = ({ topic, onVote }) => {
  const formattedDate = useMemo(() => {
    return new Date(topic.created_at).toLocaleString("ko-KR", {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  }, [topic.created_at]);

  const formattedExpiresAt = useMemo(() => {
    if (!topic.expires_at) return null;
    return new Date(topic.expires_at).toLocaleString("ko-KR", {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  }, [topic.expires_at]);

  return (
    <Link to={`/topic/${topic.topic_id}`}>
      <div
        className={`relative flex flex-col p-4 h-full border-2 border-emerald-300 rounded-lg transition-shadow hover:shadow-lg ${
          (topic.has_voted || topic.is_closed) ? "bg-gray-100" : "bg-white"
        }`}
      >
        {(topic.has_voted || topic.is_closed) && (
          <div className="absolute inset-0 z-10 flex items-center justify-center bg-white/70 rounded-lg">
            <span className="px-6 py-4 text-xl font-bold text-white bg-emerald-500 rounded-lg">
              {topic.has_voted ? "이미 투표한 토픽입니다" : "마감된 토픽입니다"}
            </span>
          </div>
        )}

        <div className="flex-1 flex flex-col">
          <div className="mb-2 flex justify-between items-start">
            <h3 className="text-xl font-semibold text-emerald-600 line-clamp-2">{topic.title}</h3>
            {topic.category && (
              <span className="px-2 py-1 text-xs font-medium bg-emerald-100 text-emerald-800 rounded-full">
                {topic.category}
              </span>
            )}
          </div>

          <p className="mb-4 text-sm text-gray-500 line-clamp-2">{topic.description}</p>

          <div className="mt-auto pt-4 text-xs text-gray-400 border-t border-gray-300">
            <span>생성일: {formattedDate}</span>
            <span className="ml-4 text-red-500 font-semibold">
              마감일: {formattedExpiresAt ?? "기한 없음"}
            </span>
          </div>
        </div>
      </div>
    </Link>
  );
};

export default memo(TopicCard);
