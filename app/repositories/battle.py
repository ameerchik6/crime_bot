from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.battle import PvPBattle
from app.repositories.base import BaseRepository


class BattleRepository(BaseRepository):
    async def create_battle(
        self,
        attacker_id: int,
        defender_id: int,
        winner_id: int | None,
        attacker_damage: int,
        defender_damage: int,
        reward: int,
    ) -> PvPBattle:
        battle = PvPBattle(
            group_id=self.group_id,
            attacker_id=attacker_id,
            defender_id=defender_id,
            winner_id=winner_id,
            attacker_damage=attacker_damage,
            defender_damage=defender_damage,
            reward=reward,
        )
        self.session.add(battle)
        await self.session.flush()
        return battle

    async def get_battles_for_user(self, user_id: int, limit: int = 10) -> list[PvPBattle]:
        result = await self.session.execute(
            select(PvPBattle)
            .where(
                PvPBattle.group_id == self.group_id,
                (PvPBattle.attacker_id == user_id) | (PvPBattle.defender_id == user_id),
            )
            .order_by(PvPBattle.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
