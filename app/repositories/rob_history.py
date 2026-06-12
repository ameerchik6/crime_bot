from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.rob_history import RobHistory
from app.repositories.base import BaseRepository


class RobHistoryRepository(BaseRepository):
    async def create_rob(
        self,
        attacker_id: int,
        victim_id: int,
        amount: int,
        success: bool,
    ) -> RobHistory:
        rob_entry = RobHistory(
            group_id=self.group_id,
            attacker_id=attacker_id,
            victim_id=victim_id,
            amount=amount,
            success=success,
        )
        self.session.add(rob_entry)
        await self.session.flush()
        return rob_entry

    async def get_history_for_user(self, user_id: int, limit: int = 10) -> list[RobHistory]:
        result = await self.session.execute(
            select(RobHistory)
            .where(
                RobHistory.group_id == self.group_id,
                (RobHistory.attacker_id == user_id) | (RobHistory.victim_id == user_id),
            )
            .order_by(RobHistory.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
