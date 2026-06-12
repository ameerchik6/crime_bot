import random
import string

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.vehicle import VehicleRepository


CATALOG = {
    "Lada": {"price": 1500, "speed": 40, "protection": 10},
    "Toyota": {"price": 3000, "speed": 60, "protection": 20},
    "BMW": {"price": 5000, "speed": 80, "protection": 30},
}


def generate_plate() -> str:
    letters = "".join(random.choices(string.ascii_uppercase, k=3))
    digits = "".join(random.choices(string.digits, k=3))
    return letters + digits


class GarageService:
    SELL_MULTIPLIER = 0.7

    def __init__(self, session: AsyncSession, group_id: int):
        self.session = session
        self.group_id = group_id
        self.vehicle_repo = VehicleRepository(session, group_id)

    async def buy_vehicle(self, user: User, model_name: str) -> dict:
        if model_name not in CATALOG:
            return {"success": False, "reason": "unknown_model"}

        info = CATALOG[model_name]
        if user.money < info["price"]:
            return {"success": False, "reason": "no_money", "needed": info["price"]}

        user.money -= info["price"]
        plate = generate_plate()
        vehicle = await self.vehicle_repo.add_vehicle(
            user.id, model_name, plate, info["speed"], info["protection"]
        )
        await self.session.flush()
        return {
            "success": True,
            "vehicle": vehicle,
            "price": info["price"],
        }

    async def sell_vehicle(self, user: User, vehicle_id: int) -> dict:
        vehicle = await self.vehicle_repo.get_vehicle(vehicle_id, user.id)
        if not vehicle:
            return {"success": False, "reason": "not_found"}

        if vehicle.model_name not in CATALOG:
            sell_price = 100
        else:
            sell_price = int(CATALOG[vehicle.model_name]["price"] * self.SELL_MULTIPLIER)

        await self.vehicle_repo.remove_vehicle(vehicle_id, user.id)
        user.money += sell_price
        await self.session.flush()
        return {"success": True, "price": sell_price, "vehicle_name": vehicle.model_name}
