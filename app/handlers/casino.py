from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.services.casino import RouletteService, SlotsService
from app.keyboards.casino import (
    get_casino_menu,
    get_roulette_bet,
    get_roulette_color,
    get_slots_bet,
)
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.callback_query(F.data.startswith("menu:casino:"))
async def menu_casino(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    owner_id = int(parts[2])
    if not await check_owner(callback, owner_id):
        return

    text = (
        "🎰 Казино\n\n"
        "Выбери игру:"
    )
    await safe_edit(callback, text, reply_markup=get_casino_menu(owner_id))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^casino:roulette:\d+$"))
async def casino_roulette(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    owner_id = int(parts[2])
    if not await check_owner(callback, owner_id):
        return

    text = (
        "🎡 Рулетка\n\n"
        "Выбери сумму ставки:"
    )
    await safe_edit(callback, text, reply_markup=get_roulette_bet(owner_id))
    await callback.answer()


@router.callback_query(F.data.startswith("casino:roulette:bet:"))
async def casino_roulette_bet(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    owner_id = int(parts[4])
    if not await check_owner(callback, owner_id):
        return

    text = (
        "🎡 Рулетка\n\n"
        "Выбери цвет:"
    )
    await safe_edit(callback, text, reply_markup=get_roulette_color(int(parts[3]), owner_id))
    await callback.answer()


@router.callback_query(F.data.startswith("casino:roulette:spin:"))
async def casino_roulette_spin(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    color = parts[3]
    amount = int(parts[4])
    owner_id = int(parts[5])
    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        service = RouletteService()
        result = await service.bet(user, session, amount, color)

        color_names = {"red": "🔴 Красное", "black": "⚫ Чёрное", "green": "🟢 Зелёное"}
        rolled = color_names.get(result["result"], result["result"])

        if result["won"]:
            text = (
                "🎡 Рулетка\n\n"
                f"Выпало: {rolled}\n\n"
                f"🎉 Ты выиграл ${result['win']}!\n"
                f"💰 Деньги: ${user.money}"
            )
        else:
            text = (
                "🎡 Рулетка\n\n"
                f"Выпало: {rolled}\n\n"
                f"😔 Ты проиграл ${amount}.\n"
                f"💰 Деньги: ${user.money}"
            )

        await user_repo.update(user)
        await session.commit()
        await safe_edit(callback, text, reply_markup=get_roulette_color(amount, owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^casino:slots:\d+$"))
async def casino_slots(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    owner_id = int(parts[2])
    if not await check_owner(callback, owner_id):
        return

    text = (
        "🎰 Слоты\n\n"
        "Выбери сумму ставки:"
    )
    await safe_edit(callback, text, reply_markup=get_slots_bet(owner_id))
    await callback.answer()


@router.callback_query(F.data.startswith("casino:slots:spin:"))
async def casino_slots_spin(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    bet = int(parts[3])
    owner_id = int(parts[4])
    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        service = SlotsService()
        result = await service.spin(user, session, bet)

        reels_str = " | ".join(result["reels"])

        if result["won"]:
            text = (
                "🎰 Слоты\n\n"
                f"[ {reels_str} ]\n\n"
                f"🎉 Ты выиграл ${result['win']}!\n"
                f"💰 Деньги: ${user.money}"
            )
        else:
            text = (
                "🎰 Слоты\n\n"
                f"[ {reels_str} ]\n\n"
                f"😔 Ты проиграл ${bet}.\n"
                f"💰 Деньги: ${user.money}"
            )

        await user_repo.update(user)
        await session.commit()
        await safe_edit(callback, text, reply_markup=get_slots_bet(owner_id))
        await callback.answer()
