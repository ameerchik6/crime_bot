from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.services.crime import CrimeService
from app.keyboards.main import get_crime_menu
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.callback_query(F.data.startswith("menu:crime:"))
async def menu_crime(callback: CallbackQuery, group_id: int):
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

        text = (
            f"🔪 Преступления\n\n"
            f"⚡ Энергия: {user.energy}/100\n"
            f"🚨 Розыск: {user.wanted_level}\n\n"
            f"Выбери преступление:"
        )
        await safe_edit(callback, text, reply_markup=get_crime_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^crime:pickpocket:\d+$"))
async def crime_pickpocket(callback: CallbackQuery, group_id: int):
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

        crime_service = CrimeService()
        result = await crime_service.commit_crime(user, session, group_id)
        await session.commit()

        if result["success"]:
            text = (
                f"✅ Карманная кража успешна!\n\n"
                f"💰 Заработок: ${result['reward']}\n"
                f"⚡ Энергия: {user.energy}/100\n"
                f"💰 Баланс: ${user.money}"
            )
        else:
            if result["reason"] == "no_energy":
                text = "⚡ Недостаточно энергии! Подожди или восстанови её."
            else:
                text = (
                    f"❌ Пойман!\n\n"
                    f"🚨 Розыск: {user.wanted_level}\n"
                    f"💸 Штраф: ${result['fine']}\n"
                    f"💰 Баланс: ${user.money}\n"
                    f"⚡ Энергия: {user.energy}/100"
                )

        await safe_edit(callback, text, reply_markup=get_crime_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^crime:robbery:\d+$"))
async def crime_robbery(callback: CallbackQuery, group_id: int):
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

        if user.energy < 40:
            await callback.answer("⚡ Недостаточно энергии! Нужно 40.")
            return

        user.energy -= 40

        import random
        if random.randint(1, 100) <= 45:
            reward = random.randint(100, 400)
            user.money += reward
            text = (
                f"✅ Ограбление успешно!\n\n"
                f"💰 Заработок: ${reward}\n"
                f"⚡ Энергия: {user.energy}/100\n"
                f"💰 Баланс: ${user.money}"
            )
        else:
            user.wanted_level += 2
            fine = random.randint(50, 200)
            user.money = max(0, user.money - fine)
            text = (
                f"❌ Пойман полицией!\n\n"
                f"🚨 Розыск: {user.wanted_level}\n"
                f"💸 Штраф: ${fine}\n"
                f"💰 Баланс: ${user.money}\n"
                f"⚡ Энергия: {user.energy}/100"
            )

        await session.commit()
        await safe_edit(callback, text, reply_markup=get_crime_menu(owner_id))
        await callback.answer()
