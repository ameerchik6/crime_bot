from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.gang import Gang
from app.repositories.base import BaseRepository


class GangRepository(BaseRepository):
    async def get_by_name(self, name: str) -> Gang | None:
        result = await self.session.execute(
            select(Gang).where(
                Gang.name == name,
                Gang.group_id == self.group_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_leader(self, leader_id: int) -> Gang | None:
        result = await self.session.execute(
            select(Gang).where(
                Gang.leader_id == leader_id,
                Gang.group_id == self.group_id,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, name: str, leader_id: int) -> Gang:
        gang = Gang(
            group_id=self.group_id,
            name=name,
            leader_id=leader_id,
        )
        self.session.add(gang)
        await self.session.flush()
        return gang
