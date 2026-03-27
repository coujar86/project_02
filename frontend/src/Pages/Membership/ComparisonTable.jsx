import React from "react";
import { featureComparison } from "../../constants/memberships";

const ComparisonTable = () => {
  return (
    <div className="overflow-x-auto mt-16 mb-8">
      <table className="w-full border-collapse bg-white rounded-lg shadow-lg">
        <thead>
          <tr className="bg-gray-100">
            <th className="p-4 text-left border-b">기능</th>
            <th className="p-4 text-center border-b text-amber-800">브론즈</th>
            <th className="p-4 text-center border-b text-gray-600">실버</th>
            <th className="p-4 text-center border-b text-yellow-600">골드</th>
            <th className="p-4 text-center border-b text-emerald-600">VIP</th>
          </tr>
        </thead>
        <tbody>
          {featureComparison.map((feature, index) => (
            <tr
              key={index}
              className={index % 2 === 0 ? "bg-gray-50" : "bg-white"}
            >
              <td className="p-4 border-b font-medium">{feature.name}</td>
              <td className="p-4 text-center border-b">{feature.bronze}</td>
              <td className="p-4 text-center border-b">{feature.silver}</td>
              <td className="p-4 text-center border-b">{feature.gold}</td>
              <td className="p-4 text-center border-b">{feature.vip}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default ComparisonTable;
