from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.services.daily import DailyService
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit
from app.keyboards.main import get_back_button

router = Router()


@router.callback_query(F.data.startswith("menu:daily:"))
async def menu_daily(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    owner_id = int(parts[2])
    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        daily = DailyService(user_repo)
        amount = await daily.claim_daily(user)

        if amount is not None:
            text = (
                f"🎁 Ежедневный бонус!\n\n"
                f"Ты получил ${amount}!\n"
                f"💰 Деньги: ${user.money}"
            )
        else:
            time_left = await daily.get_time_left(user)
            hours = int(time_left.total_seconds() // 3600)
            minutes = int((time_left.total_seconds() % 3600) // 60)
            text = f"🎁 Бонус уже получен!\n\nДо следующего бонуса: {hours}ч {minutes}м."
            await safe_edit(callback, text, reply_markup=get_back_button(owner_id))
            await callback.answer()
            text = (
                f"🎁 Ежедневный бонус\n\n"
                f"Ты уже забирал бонус сегодня!\n"
                f"⏰ Следующий бонус через: {hours}ч {minutes}м"
            )

        await safe_edit(callback, text, reply_markup=get_back_button(owner_id))
        await callback.answer()
