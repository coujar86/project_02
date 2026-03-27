import React from "react";

const FormField = ({
  label,
  name,
  value,
  onChange,
  placeholder,
  required = true,
  type = "text",
  min,
}) => {
  return (
    <div>
      <label className="block text-sm font-semibold text-gray-700 mb-2">
        {label} {required && <span className="text-red-500">*</span>}
      </label>
      {type === "textarea" ? (
        <textarea
          name={name}
          value={value}
          onChange={onChange}
          required={required}
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 h-24"
          placeholder={placeholder}
        />
      ) : (
        <input
          name={name}
          value={value}
          onChange={onChange}
          required={required}
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
          placeholder={placeholder}
          type={type}
          min={min}
        />
      )}
    </div>
  );
};

export default FormField;
