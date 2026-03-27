from sqlalchemy.ext.asyncio import AsyncSession
from app.db.crud.topic import TopicCrud
from app.core.config import get_settings
from app.db.models import User


settings = get_settings()


class MembershipManager:
    @staticmethod
    async def can_user_post(db: AsyncSession, user: User) -> bool:
        post_count = await TopicCrud.count_by_user_id(db, user_id=user.user_id)
        post_limit = settings.membership_post_limits.get(user.membership_level, 1)
        # return post_count < post_limit
        return True

    @staticmethod
    async def get_user_post_limit(user: User) -> int:
        return settings.membership_post_limits.get(user.membership_level, 1)

    @staticmethod
    async def product_name_to_membership_level(product_name: str | None) -> str:
        if not product_name:
            return "bronze"
        product_name = product_name.lower()

        if "vip" in product_name:
            return "vip"
        elif "gold" in product_name or "골드" in product_name:
            return "gold"
        elif "silver" in product_name or "실버" in product_name:
            return "silver"
        else:
            return "bronze"
