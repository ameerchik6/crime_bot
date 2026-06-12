from typing import Callable, Awaitable, Any
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from app.db.session import async_session
from app.services.auth import AuthService


class AutoRegisterMiddleware(BaseMiddleware):
    """Автоматически регистрирует пользователя, если его нет в базе."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        # Извлекаем group_id из данных middleware
        group_id = data.get("group_id")
        if not group_id:
            return await handler(event, data)

        # Определяем telegram_id, имя пользователя и username
        telegram_id = None
        user_name = None
        username = None

        if isinstance(event, Message):
            telegram_id = event.from_user.id
            user_name = event.from_user.first_name or "Новичок"
            username = event.from_user.username
        elif isinstance(event, CallbackQuery) and event.from_user:
            telegram_id = event.from_user.id
            user_name = event.from_user.first_name or "Новичок"
            username = event.from_user.username

        if not telegram_id:
            return await handler(event, data)

        # Автоматическая регистрация
        async with async_session() as session:
            auth = AuthService(session, group_id)
            user, is_new = await auth.register_or_get(telegram_id, user_name, username)

        return await handler(event, data)