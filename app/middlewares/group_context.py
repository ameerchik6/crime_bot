from typing import Callable, Awaitable, Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery


class GroupContextMiddleware(BaseMiddleware):
    """Извлекает group_id из чата для Message и CallbackQuery."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if isinstance(event, Message):
            data["group_id"] = event.chat.id
        elif isinstance(event, CallbackQuery) and event.message:
            data["group_id"] = event.message.chat.id
        return await handler(event, data)
