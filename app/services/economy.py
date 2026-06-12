from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.user import UserRepository


class EconomyService:
    def __init__(self, session: AsyncSession, group_id: int):
        self.session = session
        self.group_id = group_id
        self.user_repo = UserRepository(session, group_id)

    async def regenerate_energy(self, user: User, amount: int = 10) -> int:
        """Восстановить энергию пользователя. Возвращает фактическое восстановленное количество."""
        old = user.energy
        user.energy = min(100, user.energy + amount)
        await self.session.commit()
        return user.energy - old
