import random

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.stats import Stats
from app.models.inventory import Inventory
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    async def get_by_telegram_id(self, telegram_id: int) -> User | None:
        """Получить пользователя по telegram_id с фильтрацией по group_id."""
        result = await self.session.execute(
            select(User).where(
                User.telegram_id == telegram_id,
                User.group_id == self.group_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> User | None:
        """Получить пользователя по Telegram username (без @)."""
        result = await self.session.execute(
            select(User).where(
                User.username == username,
                User.group_id == self.group_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> User | None:
        """Получить пользователя по имени (частичное совпадение)."""
        result = await self.session.execute(
            select(User).where(
                User.name.ilike(f"%{name}%"),
                User.group_id == self.group_id,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, telegram_id: int, name: str, username: str | None = None) -> User:
        """Создать нового пользователя в текущей группе."""
        user = User(
            telegram_id=telegram_id,
            group_id=self.group_id,
            name=name,
            username=username,
        )
        self.session.add(user)
        await self.session.flush()

        stats = Stats(
            user_id=user.id,
            group_id=self.group_id,
            strength=random.randint(1, 3),
            agility=random.randint(1, 3),
            intellect=random.randint(1, 3),
            charisma=random.randint(1, 3),
            stamina=random.randint(1, 3),
        )
        self.session.add(stats)

        inventory = Inventory(
            user_id=user.id,
            group_id=self.group_id,
            item_type="weapon",
            item_id="knife",
        )
        self.session.add(inventory)

        inventory2 = Inventory(
            user_id=user.id,
            group_id=self.group_id,
            item_type="armor",
            item_id="jacket",
        )
        self.session.add(inventory2)

        await self.session.flush()
        return user

    async def update(self, user: User) -> None:
        """Обновить данные пользователя."""
        await self.session.flush()

    async def get_stats(self, user_id: int) -> Stats | None:
        """Получить статистику пользователя."""
        result = await self.session.execute(
            select(Stats).where(
                Stats.user_id == user_id,
                Stats.group_id == self.group_id,
            )
        )
        return result.scalar_one_or_none()

    async def update_stats(self, stats: Stats) -> None:
        """Обновить статистику пользователя."""
        await self.session.flush()

    async def get_inventory(self, user_id: int) -> list[Inventory]:
        """Получить инвентарь пользователя."""
        result = await self.session.execute(
            select(Inventory).where(
                Inventory.user_id == user_id,
                Inventory.group_id == self.group_id,
            )
        )
        return list(result.scalars().all())
