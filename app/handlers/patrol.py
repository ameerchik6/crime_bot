from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.filters import Command

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.services.patrol import PatrolService
from app.keyboards.main import get_main_menu, get_back_button
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.message(Command("патруль"))
async def cmd_patrol(message: Message, group_id: int):
    """Команда для запуска патруля"""
    if message.chat.type == "private":
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(message.from_user.id)
        if not user:
            await message.answer("Сначала напиши /start чтобы зарегистрироваться")
            return

        patrol_service = PatrolService()
        result = await patrol_service.do_patrol(user, session)
        await session.commit()

        if result["success"]:
            status = patrol_service.get_wanted_status(result["new_wanted_level"])
            text = (
                f"🚔 Патруль завершен!\n\n"
                f"🚨 Розыск: {result['new_wanted_level']}/5\n"
                f"📞 Статус: {status}"
            )
        else:
            text = (
                f"🚔 Патруль завершен!\n\n"
                f"⚠️ Максимальный уровень розыска достигнут!\n"
                f"🚨 Розыск: 5/5"
            )

        await message.answer(text)


@router.callback_query(F.data.startswith("menu:patrol:"))
async def menu_patrol(callback: CallbackQuery, group_id: int):
    """Обработка нажатия на кнопку патруля в профиле"""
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

        patrol_service = PatrolService()
        result = await patrol_service.do_patrol(user, session)
        await session.commit()

        if result["success"]:
            status = patrol_service.get_wanted_status(result["new_wanted_level"])
            text = (
                f"🚔 Патруль завершен!\n\n"
                f"🚨 Розыск: {result['new_wanted_level']}/5\n"
                f"📞 Статус: {status}"
            )
        else:
            text = (
                f"🚔 Патруль завершен!\n\n"
                f"⚠️ Максимальный уровень розыска достигнут!\n"
                f"🚨 Розыск: 5/5"
            )

        await safe_edit(callback, text, reply_markup=get_back_button(owner_id))
        await callback.answer()
