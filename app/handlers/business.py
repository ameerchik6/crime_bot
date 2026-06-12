from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.repositories.business import BusinessRepository
from app.services.business import BusinessService
from app.keyboards.business import get_business_list, get_business_catalog, get_business_actions
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.callback_query(F.data.startswith("menu:business:"))
async def menu_business(callback: CallbackQuery, group_id: int):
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

        business_repo = BusinessRepository(session, group_id)
        businesses = await business_repo.get_by_user(user.id)

        if not businesses:
            text = (
                "🏙️ Бизнес\n\n"
                "У тебя пока нет бизнесов.\n"
                "Купи свой первый бизнес!"
            )
        else:
            total = sum(b.income_per_hour * b.level for b in businesses)
            text = (
                "🏙️ Бизнес\n\n"
                f"📊 Всего бизнесов: {len(businesses)}\n"
                f"💰 Доход в час: ${total}\n"
                f"💵 Баланс: ${user.money}\n\n"
                "Выбери бизнес:"
            )

        await safe_edit(callback, text, reply_markup=get_business_list(businesses, owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^business:catalog:\d+$"))
async def business_catalog(callback: CallbackQuery, group_id: int):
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
            "🛒 Каталог бизнесов\n\n"
            f"💵 Баланс: ${user.money}\n\n"
            "Выбери бизнес для покупки:"
        )
        await safe_edit(callback, text, reply_markup=get_business_catalog(owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^business:buy:[A-Za-z]+:\d+$"))
async def business_buy_model(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    business_name = parts[2]
    owner_id = int(parts[3])

    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        business_repo = BusinessRepository(session, group_id)
        service = BusinessService(business_repo, user_repo)
        result = await service.buy_business(user, business_name)
        await session.commit()

        if result["success"]:
            text = (
                f"✅ Бизнес куплен!\n\n"
                f"🏢 {result['name']}\n"
                f"💸 Потрачено: ${result['cost']}\n"
                f"💵 Баланс: ${user.money}"
            )
        elif result["reason"] == "already_owned":
            text = "❌ У тебя уже есть этот бизнес!"
        elif result["reason"] == "no_money":
            text = "❌ Недостаточно денег!"
        else:
            text = "❌ Бизнес не найден!"

        await safe_edit(callback, text, reply_markup=get_business_catalog(owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^business:info:\d+:\d+$"))
async def business_info(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    business_id = int(parts[2])
    owner_id = int(parts[3])

    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        business_repo = BusinessRepository(session, group_id)
        service = BusinessService(business_repo, user_repo)
        result = await service.get_business_info(user, business_id)

        if not result["success"]:
            await callback.answer("Бизнес не найден!")
            return

        b = result["business"]
        text = (
            f"🏢 {b.name}\n\n"
            f"📊 Уровень: {b.level}\n"
            f"💰 Доход/час: ${b.income_per_hour}\n"
            f"⏳ Накоплено: ${result['pending_income']} ({int(result['hours'])}ч)\n"
            f"💵 Баланс: ${user.money}\n\n"
            f"⬆️ Стоимость апгрейда: ${result['upgrade_cost']}"
        )
        await safe_edit(callback, text, reply_markup=get_business_actions(business_id, owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^business:collect:\d+:\d+$"))
async def business_collect(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    business_id = int(parts[2])
    owner_id = int(parts[3])

    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        business_repo = BusinessRepository(session, group_id)
        service = BusinessService(business_repo, user_repo)
        result = await service.collect_income(user, business_id)
        await session.commit()

        if result["success"]:
            text = (
                f"✅ Доход собран!\n\n"
                f"💰 Получено: ${result['income']}\n"
                f"💵 Баланс: ${result['balance']}"
            )
        elif result["reason"] == "too_soon":
            text = f"⏳ Подожди ещё {result['minutes_left']} мин!"
        else:
            text = "❌ Бизнес не найден!"

        await safe_edit(callback, text, reply_markup=get_business_actions(business_id, owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^business:upgrade:\d+:\d+$"))
async def business_upgrade(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    business_id = int(parts[2])
    owner_id = int(parts[3])

    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        business_repo = BusinessRepository(session, group_id)
        service = BusinessService(business_repo, user_repo)
        result = await service.upgrade_business(user, business_id)
        await session.commit()

        if result["success"]:
            text = (
                f"⬆️ Бизнес улучшен!\n\n"
                f"📊 Уровень: {result['level']}\n"
                f"💰 Доход/час: ${result['income']}\n"
                f"💸 Потрачено: ${result['cost']}\n"
                f"💵 Баланс: ${result['balance']}"
            )
        elif result["reason"] == "no_money":
            text = f"❌ Недостаточно денег! Нужно: ${result['cost']}"
        else:
            text = "❌ Бизнес не найден!"

        await safe_edit(callback, text, reply_markup=get_business_actions(business_id, owner_id))
        await callback.answer()
