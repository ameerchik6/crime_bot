from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramBadRequest


async def safe_edit(callback: CallbackQuery, text: str, reply_markup=None):
    try:
        await callback.message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest:
        pass
