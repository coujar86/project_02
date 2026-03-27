export const memberships = [
  {
    title: "Bronze",
    color: "bg-gradient-to-br from-amber-700 to-amber-900",
    price: 0,
    topics: "총 1회",
    features: ["기본 댓글 기능", "브론즈 뱃지 제공"],
  },
  {
    title: "Silver",
    color: "bg-gradient-to-br from-gray-400 to-gray-600",
    price: 1000,
    topics: "총 3회",
    features: ["모든 브론즈 혜택", "실버 뱃지 제공"],
  },
  {
    title: "Gold",
    color: "bg-gradient-to-br from-yellow-500 to-yellow-700",
    price: 1000,
    topics: "총 6회",
    features: ["모든 실버 혜택", "골드 뱃지 제공"],
  },
  {
    title: "VIP",
    color: "bg-gradient-to-br from-emerald-500 to-emerald-700",
    price: 1000,
    topics: "총 15회",
    features: ["모든 골드 혜택", "VIP 뱃지 제공"],
  },
];

export const featureComparison = [
  { name: "토픽 생성", bronze: "1회", silver: "3회", gold: "6회", vip: "15회" },
  { name: "댓글 기능", bronze: "⭕", silver: "⭕", gold: "⭕", vip: "⭕" },
  {
    name: "멤버십 뱃지",
    bronze: "❌",
    silver: "실버",
    gold: "골드",
    vip: "VIP",
  },
  { name: "1:1 상담", bronze: "❌", silver: "❌", gold: "❌", vip: "⭕" },
];
