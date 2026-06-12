from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.vehicle import Vehicle
from app.repositories.base import BaseRepository


class VehicleRepository(BaseRepository):
    async def get_by_user(self, user_id: int) -> list[Vehicle]:
        result = await self.session.execute(
            select(Vehicle).where(
                Vehicle.user_id == user_id,
                Vehicle.group_id == self.group_id,
            )
        )
        return list(result.scalars().all())

    async def get_vehicle(self, vehicle_id: int, user_id: int) -> Vehicle | None:
        result = await self.session.execute(
            select(Vehicle).where(
                Vehicle.id == vehicle_id,
                Vehicle.user_id == user_id,
                Vehicle.group_id == self.group_id,
            )
        )
        return result.scalar_one_or_none()

    async def add_vehicle(
        self, user_id: int, model_name: str, plate: str, speed: int, protection: int, stolen: bool = False
    ) -> Vehicle:
        vehicle = Vehicle(
            user_id=user_id,
            group_id=self.group_id,
            model_name=model_name,
            plate=plate,
            speed=speed,
            protection=protection,
            stolen=stolen,
        )
        self.session.add(vehicle)
        await self.session.flush()
        return vehicle

    async def remove_vehicle(self, vehicle_id: int, user_id: int) -> bool:
        vehicle = await self.get_vehicle(vehicle_id, user_id)
        if not vehicle:
            return False
        await self.session.delete(vehicle)
        await self.session.flush()
        return True
