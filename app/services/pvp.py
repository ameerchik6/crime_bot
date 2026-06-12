import random

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.stats import Stats
from app.models.battle import PvPBattle
from app.repositories.user import UserRepository
from app.repositories.battle import BattleRepository
from app.repositories.vehicle import VehicleRepository


class PvPService:
    ENERGY_COST = 50

    async def find_opponent(self, user: User, session: AsyncSession, group_id: int) -> User | None:
        result = await session.execute(
            select(User)
            .where(
                User.group_id == group_id,
                User.id != user.id,
            )
        )
        opponents = list(result.scalars().all())
        if not opponents:
            return None
        return random.choice(opponents)

    async def get_vehicle_bonus(self, user_id: int, session: AsyncSession, group_id: int) -> dict:
        vehicle_repo = VehicleRepository(session, group_id)
        vehicles = await vehicle_repo.get_by_user(user_id)
        if not vehicles:
            return {"speed": 0, "protection": 0}
        best_vehicle = max(vehicles, key=lambda v: v.speed)
        return {"speed": best_vehicle.speed, "protection": best_vehicle.protection}

    def calculate_damage(
        self,
        attacker_stats: Stats | None,
        defender_stats: Stats | None,
        vehicle_speed: int = 0,
        vehicle_protection: int = 0,
    ) -> int:
        attacker_strength = attacker_stats.strength if attacker_stats else 1
        attacker_agility = attacker_stats.agility if attacker_stats else 1
        defender_stamina = defender_stats.stamina if defender_stats else 1

        base_damage = attacker_strength * 2 + attacker_agility + vehicle_speed
        defense = defender_stamina + vehicle_protection
        damage = max(1, base_damage - defense)
        return damage

    def calculate_robbery_chance(
        self,
        attacker_stats: Stats | None,
        defender_stats: Stats | None,
    ) -> float:
        """
        Calculate robbery success probability based on stats.
        Returns a float between 0.0 and 1.0.
        """
        attacker_score = (attacker_stats.strength if attacker_stats else 1) + \
                         (attacker_stats.agility if attacker_stats else 1)
        defender_score = (defender_stats.stamina if defender_stats else 1) + \
                         (defender_stats.strength if defender_stats else 1)
        
        # Ensure total is not zero
        total = attacker_score + defender_score
        if total == 0:
            return 0.5
        
        return attacker_score / total

    async def execute_battle(
        self,
        attacker: User,
        defender: User,
        attacker_stats: Stats | None,
        defender_stats: Stats | None,
        session: AsyncSession,
        group_id: int,
    ) -> dict:
        if attacker.energy < self.ENERGY_COST:
            return {"success": False, "reason": "no_energy"}

        attacker.energy -= self.ENERGY_COST

        attacker_vehicle = await self.get_vehicle_bonus(attacker.id, session, group_id)
        defender_vehicle = await self.get_vehicle_bonus(defender.id, session, group_id)

        attacker_damage = self.calculate_damage(
            attacker_stats, defender_stats,
            vehicle_speed=attacker_vehicle["speed"],
            vehicle_protection=defender_vehicle["protection"],
        )
        defender_damage = self.calculate_damage(
            defender_stats, attacker_stats,
            vehicle_speed=defender_vehicle["speed"],
            vehicle_protection=attacker_vehicle["protection"],
        )

        attacker_damage = int(attacker_damage * random.uniform(0.7, 1.3))
        defender_damage = int(defender_damage * random.uniform(0.7, 1.3))

        attacker.health = max(0, attacker.health - defender_damage)
        defender.health = max(0, defender.health - attacker_damage)

        if attacker_damage > defender_damage:
            winner_id = attacker.id
        elif defender_damage > attacker_damage:
            winner_id = defender.id
        else:
            winner_id = None

        if attacker_damage < defender_damage and random.random() < 0.015:
            winner_id = attacker.id
        elif defender_damage < attacker_damage and random.random() < 0.015:
            winner_id = defender.id

        reward = 0
        if winner_id == attacker.id:
            reward = random.randint(200, 500)
            defender.money = max(0, defender.money - reward)
            attacker.money += reward
        elif winner_id == defender.id:
            reward = random.randint(200, 500)
            attacker.money = max(0, attacker.money - reward)
            defender.money += reward

        battle_repo = BattleRepository(session, group_id)
        await battle_repo.create_battle(
            attacker_id=attacker.id,
            defender_id=defender.id,
            winner_id=winner_id,
            attacker_damage=attacker_damage,
            defender_damage=defender_damage,
            reward=reward,
        )

        return {
            "success": True,
            "attacker_damage": attacker_damage,
            "defender_damage": defender_damage,
            "winner_id": winner_id,
            "reward": reward,
        }
