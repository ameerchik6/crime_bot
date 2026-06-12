import random

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.services.shop import ShopService


class CrimeService:
    ENERGY_COST = 25

    async def commit_crime(self, user: User, session: AsyncSession, group_id: int) -> dict:
        if user.energy < self.ENERGY_COST:
            return {"success": False, "reason": "no_energy"}

        user.energy -= self.ENERGY_COST

        shop = ShopService()
        crime_bonus = await shop.get_crime_bonus(user.id, session, group_id)

        success_chance = 60 + (user.wanted_level * 2) + crime_bonus
        success_chance = min(success_chance, 95)

        if random.randint(1, 100) <= success_chance:
            reward = random.randint(50, 200)
            user.money += reward
            return {"success": True, "reward": reward}
        else:
            user.wanted_level += 1
            fine = random.randint(20, 100)
            user.money = max(0, user.money - fine)
            return {"success": False, "reason": "caught", "fine": fine}
