from datetime import datetime, timezone

from app.models.user import User
from app.models.business import Business
from app.repositories.business import BusinessRepository
from app.repositories.user import UserRepository


BUSINESS_CATALOG = {
    "Lavka": {"price": 2000, "income": 100},
    "Casino": {"price": 10000, "income": 500},
    "Mine": {"price": 5000, "income": 250},
}

UPGRADE_MULTIPLIER = 1.5


class BusinessService:
    def __init__(
        self,
        business_repo: BusinessRepository,
        user_repo: UserRepository,
    ):
        self.business_repo = business_repo
        self.user_repo = user_repo

    async def buy_business(self, user: User, business_name: str) -> dict:
        if business_name not in BUSINESS_CATALOG:
            return {"success": False, "reason": "invalid"}

        catalog = BUSINESS_CATALOG[business_name]

        existing = await self.business_repo.get_by_user(user.id)
        for b in existing:
            if b.name == business_name:
                return {"success": False, "reason": "already_owned"}

        if user.money < catalog["price"]:
            return {"success": False, "reason": "no_money"}

        user.money -= catalog["price"]
        business = await self.business_repo.add_business(
            user.id, business_name, catalog["income"], catalog["price"]
        )
        await self.user_repo.update(user)

        return {
            "success": True,
            "business_id": business.id,
            "name": business_name,
            "cost": catalog["price"],
        }

    async def collect_income(self, user: User, business_id: int) -> dict:
        business = await self.business_repo.get_business(business_id, user.id)
        if not business:
            return {"success": False, "reason": "not_found"}

        now = datetime.now(timezone.utc)
        delta = now - business.last_collected
        hours = delta.total_seconds() / 3600

        if hours < 1:
            return {"success": False, "reason": "too_soon", "minutes_left": int((1 - hours) * 60)}

        income = int(business.income_per_hour * business.level * hours)
        user.money += income
        business.last_collected = now
        await self.user_repo.update(user)

        return {"success": True, "income": income, "balance": user.money}

    async def upgrade_business(self, user: User, business_id: int) -> dict:
        business = await self.business_repo.get_business(business_id, user.id)
        if not business:
            return {"success": False, "reason": "not_found"}

        upgrade_cost = int(business.cost * UPGRADE_MULTIPLIER * business.level)

        if user.money < upgrade_cost:
            return {"success": False, "reason": "no_money", "cost": upgrade_cost}

        user.money -= upgrade_cost
        business.level += 1
        business.income_per_hour = int(business.income_per_hour * UPGRADE_MULTIPLIER)
        await self.user_repo.update(user)

        return {
            "success": True,
            "level": business.level,
            "income": business.income_per_hour,
            "cost": upgrade_cost,
            "balance": user.money,
        }

    async def get_business_info(self, user: User, business_id: int) -> dict:
        business = await self.business_repo.get_business(business_id, user.id)
        if not business:
            return {"success": False, "reason": "not_found"}

        now = datetime.now(timezone.utc)
        delta = now - business.last_collected
        hours = delta.total_seconds() / 3600
        pending_income = int(business.income_per_hour * business.level * hours)
        upgrade_cost = int(business.cost * UPGRADE_MULTIPLIER * business.level)

        return {
            "success": True,
            "business": business,
            "pending_income": pending_income,
            "upgrade_cost": upgrade_cost,
            "hours": hours,
        }
