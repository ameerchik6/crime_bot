from aiogram.types import CallbackQuery


async def check_owner(callback: CallbackQuery, owner_telegram_id: int) -> bool:
    if callback.from_user.id != owner_telegram_id:
        await callback.answer("⚠️ Это не твоя кнопка!", show_alert=True)
        return False
    return True
