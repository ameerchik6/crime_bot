from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.services.bank import BankService
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit
from app.keyboards.bank import get_bank_menu, get_deposit_menu, get_withdraw_menu

router = Router()


@router.callback_query(F.data.startswith("menu:bank:"))
async def menu_bank(callback: CallbackQuery, group_id: int):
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

        bank = BankService(user_repo)
        balance = await bank.get_balance(user)

        text = (
            f"🏦 Банк\n\n"
            f"💳 Баланс банка: ${balance}\n"
            f"💰 Деньги: ${user.money}"
        )
        await safe_edit(callback, text, reply_markup=get_bank_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("bank:open_deposit:"))
async def open_deposit(callback: CallbackQuery, group_id: int):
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
            f"💵 Положить в банк\n\n"
            f"💰 Деньги: ${user.money}"
        )
        await safe_edit(callback, text, reply_markup=get_deposit_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("bank:open_withdraw:"))
async def open_withdraw(callback: CallbackQuery, group_id: int):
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
            f"🏧 Снять из банка\n\n"
            f"💳 Баланс банка: ${user.bank_balance}"
        )
        await safe_edit(callback, text, reply_markup=get_withdraw_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("bank:deposit:"))
async def bank_deposit(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    amount_str = parts[2]
    owner_id = int(parts[3])
    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        bank = BankService(user_repo)

        if amount_str == "all":
            amount = user.money
        else:
            amount = int(amount_str)

        success = await bank.deposit(user, amount)
        if not success:
            await callback.answer("Недостаточно денег!", show_alert=True)
            return

        balance = await bank.get_balance(user)
        text = (
            f"💵 Положено ${amount} в банк\n\n"
            f"💳 Баланс банка: ${balance}\n"
            f"💰 Деньги: ${user.money}"
        )
        await safe_edit(callback, text, reply_markup=get_deposit_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("bank:withdraw:"))
async def bank_withdraw(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    amount_str = parts[2]
    owner_id = int(parts[3])
    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        bank = BankService(user_repo)

        if amount_str == "all":
            amount = user.bank_balance
        else:
            amount = int(amount_str)

        success = await bank.withdraw(user, amount)
        if not success:
            await callback.answer("Недостаточно средств в банке!", show_alert=True)
            return

        balance = await bank.get_balance(user)
        text = (
            f"🏧 Снято ${amount} из банка\n\n"
            f"💳 Баланс банка: ${balance}\n"
            f"💰 Деньги: ${user.money}"
        )
        await safe_edit(callback, text, reply_markup=get_withdraw_menu(owner_id))
        await callback.answer()
