from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.user import UserRepository


class AuthService:
    def __init__(self, session: AsyncSession, group_id: int):
        self.session = session
        self.group_id = group_id
        self.user_repo = UserRepository(session, group_id)

    async def register_or_get(self, telegram_id: int, name: str, username: str | None = None) -> tuple[User, bool]:
        """Получить пользователя или создать нового. Возвращает (user, is_new)."""
        user = await self.user_repo.get_by_telegram_id(telegram_id)
        if user:
            if username and not user.username:
                user.username = username
            return user, False

        user = await self.user_repo.create(telegram_id, name, username)
        await self.session.commit()
        return user, True
