import React from "react";
import { FaCheckCircle } from "react-icons/fa";

const VoteButtons = ({
  voteOptions,
  voteResults,
  totalVotes,
  hasVoted,
  useVoteIndex,
  onVote,
  colors,
  isClosed,
}) => {
  const isDisabled = hasVoted || isClosed;

  return (
    <div className="space-y-4 my-6">
      {isClosed && (<div className="p-4 bg-red-100 text-red-700 font-bold rounded-lg text-center mb-4">투표가 마감되어 더 이상 참여할 수 없습니다</div>)}

      {voteOptions.map((option, idx) => {
        const selected = useVoteIndex === idx;
        const bgColor = isDisabled
          ? selected
            ? colors[idx]
            : "#E5E7EB"
          : "white";
        const borderColor = isDisabled ? "transparent" : colors[idx];
        const textColor = selected ? "text-white" : "text-gray-600";

        // voteResults가 list일 수도 있고 dict일 수도 있음.
        // 특히 dict인 경우 특정 idx의 count가 0이면 키 자체가 없어서 undefined가 될 수 있어
        // 화면 퍼센트 계산에서 NaN이 뜨는 문제가 생길 수 있음.
        const rawCount = voteResults?.[idx];
        const count =
          Number.isFinite(Number(rawCount)) ? Number(rawCount) : 0;

        return (
          <button
            key={idx}
            onClick={() => onVote(idx)}
            disabled={isDisabled}
            className={`w-full py-4 px-6 flex items-center justify-between rounded-lg text-lg font-medium transition-all duration-300 border-2
            ${
              isDisabled
                ? selected
                  ? "text-white"
                  : "bg-gray-200 text-gray-500 cursor-not-allowed"
                : ""
            }`}
            style={{ backgroundColor: bgColor, borderColor: borderColor }}
          >
            <span>{option}</span>

            {hasVoted && (
              <div className="flex items-center gap-4">
                <span className={textColor}>{count}표</span>
                <span className={textColor}>
                  {totalVotes > 0
                    ? Math.round((count / totalVotes) * 100)
                    : 0}
                  %
                </span>

                {selected && <FaCheckCircle className="w-5 h-5" />}
              </div>
            )}
          </button>
        );
      })}
    </div>
  );
};

export default VoteButtons;
