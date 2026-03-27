import React from "react";
import FormField from "./FormField";

const DEADLINE_OPTIONS = [
  { label: "기한 없음 (무제한)", value: "none" },
  { label: "1일 후", value: "1d" },
  { label: "7일 후", value: "7d" },
  { label: "1달 후", value: "1m" },
  { label: "직접 날짜 선택", value: "custom" },
];

const DeadlineSelect = ({ deadlineType, customDeadline, onChange }) => {
  const today = new Date().toISOString().split("T")[0];

  return (
    <div className="space-y-4">
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          투표 마감 설정 (23:59:59 종료){" "}
          <span className="text-red-500">*</span>
        </label>

        <select
          name="deadline_type"
          value={deadlineType}
          onChange={onChange}
          required
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 bg-white"
        >
          {DEADLINE_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </div>

      {deadlineType === "custom" && (
        <FormField
          label="마감 날짜 지정"
          name="custom_deadline"
          type="date"
          value={customDeadline}
          onChange={onChange}
          required={true}
          min={today}
        />
      )}
    </div>
  );
};

export default DeadlineSelect;