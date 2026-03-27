from enum import Enum


class MembershipLevel(str, Enum):
    bronze = "bronze"
    silver = "silver"
    gold = "gold"
    vip = "vip"

    def kor_name(self) -> str:
        return {"bronze": "브론즈", "silver": "실버", "gold": "골드", "vip": "VIP"}[
            self.value
        ]
