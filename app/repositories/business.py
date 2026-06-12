from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.business import Business
from app.repositories.base import BaseRepository


class BusinessRepository(BaseRepository):
    async def get_by_user(self, user_id: int) -> list[Business]:
        result = await self.session.execute(
            select(Business).where(
                Business.user_id == user_id,
                Business.group_id == self.group_id,
            )
        )
        return list(result.scalars().all())

    async def add_business(
        self, user_id: int, name: str, income_per_hour: int, cost: int
    ) -> Business:
        business = Business(
            user_id=user_id,
            group_id=self.group_id,
            name=name,
            income_per_hour=income_per_hour,
            cost=cost,
        )
        self.session.add(business)
        await self.session.flush()
        return business

    async def get_business(self, business_id: int, user_id: int) -> Business | None:
        result = await self.session.execute(
            select(Business).where(
                Business.id == business_id,
                Business.user_id == user_id,
                Business.group_id == self.group_id,
            )
        )
        return result.scalar_one_or_none()
