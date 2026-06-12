from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User
from app.models.inventory import Inventory


SHOP_CATALOG = {
    "Нож": {"price": 300, "crime_bonus": 5, "type": "weapon"},
    "Пистолет": {"price": 2000, "crime_bonus": 15, "type": "weapon"},
    "Автомат": {"price": 8000, "crime_bonus": 30, "type": "weapon"},
    "Бронежилет": {"price": 1500, "health_bonus": 20, "type": "armor"},
    "Аптечка": {"price": 200, "heal": 50, "type": "consumable"},
}


class ShopService:
    async def buy_item(self, user: User, item_name: str, session: AsyncSession, group_id: int) -> dict:
        if item_name not in SHOP_CATALOG:
            return {"success": False, "reason": "unknown_item"}

        item = SHOP_CATALOG[item_name]

        if user.money < item["price"]:
            return {"success": False, "reason": "no_money"}

        user.money -= item["price"]

        inventory_item = Inventory(
            user_id=user.id,
            group_id=group_id,
            item_type=item["type"],
            item_id=item_name,
        )
        session.add(inventory_item)

        return {"success": True, "item": item_name, "price": item["price"]}

    async def use_item(self, user: User, item_name: str, session: AsyncSession, group_id: int) -> dict:
        if item_name not in SHOP_CATALOG:
            return {"success": False, "reason": "unknown_item"}

        item = SHOP_CATALOG[item_name]

        if item["type"] != "consumable":
            return {"success": False, "reason": "not_usable"}

        result = await session.execute(
            select(Inventory).where(
                Inventory.user_id == user.id,
                Inventory.group_id == group_id,
                Inventory.item_id == item_name,
            )
        )
        inventory_item = result.scalar_one_or_none()

        if not inventory_item:
            return {"success": False, "reason": "not_found"}

        await session.delete(inventory_item)

        heal = item.get("heal", 0)
        user.health = min(100, user.health + heal)

        return {"success": True, "item": item_name, "healed": heal}

    async def get_inventory(self, user_id: int, session: AsyncSession, group_id: int) -> list[dict]:
        result = await session.execute(
            select(Inventory).where(
                Inventory.user_id == user_id,
                Inventory.group_id == group_id,
            )
        )
        items = list(result.scalars().all())

        inventory = []
        for inv in items:
            info = SHOP_CATALOG.get(inv.item_id, {})
            inventory.append({
                "id": inv.id,
                "item_id": inv.item_id,
                "item_type": inv.item_type,
                "crime_bonus": info.get("crime_bonus", 0),
                "health_bonus": info.get("health_bonus", 0),
                "heal": info.get("heal", 0),
            })
        return inventory

    async def get_crime_bonus(self, user_id: int, session: AsyncSession, group_id: int) -> int:
        inventory = await self.get_inventory(user_id, session, group_id)
        total = sum(i["crime_bonus"] for i in inventory)
        return total
