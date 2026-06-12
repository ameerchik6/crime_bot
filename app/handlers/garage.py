from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.repositories.vehicle import VehicleRepository
from app.services.garage import GarageService, CATALOG
from app.keyboards.garage import get_garage_list, get_catalog_keyboard, get_vehicle_keyboard
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.callback_query(F.data.startswith("menu:garage:"))
async def menu_garage(callback: CallbackQuery, group_id: int):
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

        vehicle_repo = VehicleRepository(session, group_id)
        vehicles = await vehicle_repo.get_by_user(user.id)

        if not vehicles:
            text = (
                f"🚘 Гараж\n\n"
                f"У тебя нет машин.\n"
                f"💰 Баланс: ${user.money}"
            )
        else:
            lines = [f"🚘 Гараж\n\n💰 Баланс: ${user.money}\n"]
            for v in vehicles:
                lines.append(f"• {v.model_name} | 🏎 {v.speed} | 🛡 {v.protection} | 📋 {v.plate}")
            text = "\n".join(lines)

        await safe_edit(callback, text, reply_markup=get_garage_list(vehicles, owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^garage:catalog:\d+$"))
async def garage_catalog(callback: CallbackQuery, group_id: int):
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
            f"🛒 Каталог машин\n\n"
            f"💰 Баланс: ${user.money}\n\n"
            f"Выбери машину:"
        )
        await safe_edit(callback, text, reply_markup=get_catalog_keyboard(owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^garage:buy:[A-Za-z]+:\d+$"))
async def garage_buy_model(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    model_name = parts[2]
    owner_id = int(parts[3])

    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        service = GarageService(session, group_id)
        result = await service.buy_vehicle(user, model_name)
        await session.commit()

        if result["success"]:
            v = result["vehicle"]
            text = (
                f"✅ Куплено!\n\n"
                f"🚘 {v.model_name}\n"
                f"📋 Номер: {v.plate}\n"
                f"🏎 Скорость: {v.speed}\n"
                f"🛡 Защита: {v.protection}\n\n"
                f"💰 Баланс: ${user.money}"
            )
        elif result["reason"] == "no_money":
            text = (
                f"❌ Недостаточно денег!\n\n"
                f"Нужно: ${result['needed']}\n"
                f"💰 Баланс: ${user.money}"
            )
        else:
            text = "❌ Модель не найдена в каталоге."

        await safe_edit(callback, text, reply_markup=get_catalog_keyboard(owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^garage:info:\d+:\d+$"))
async def garage_info(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    vehicle_id = int(parts[2])
    owner_id = int(parts[3])

    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        vehicle_repo = VehicleRepository(session, group_id)
        vehicle = await vehicle_repo.get_vehicle(vehicle_id, user.id)
        if not vehicle:
            await callback.answer("Машина не найдена")
            return

        sell_price = 0
        if vehicle.model_name in CATALOG:
            sell_price = int(CATALOG[vehicle.model_name]["price"] * 0.7)

        stolen_text = "Да 🚨" if vehicle.stolen else "Нет"
        text = (
            f"🚘 {vehicle.model_name}\n\n"
            f"📋 Номер: {vehicle.plate}\n"
            f"🏎 Скорость: {vehicle.speed}\n"
            f"🛡 Защита: {vehicle.protection}\n"
            f"🔓 Украдена: {stolen_text}\n\n"
            f"💰 Продажа: ${sell_price}"
        )
        await safe_edit(callback, text, reply_markup=get_vehicle_keyboard(vehicle_id, owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^garage:sell:\d+:\d+$"))
async def garage_sell(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    vehicle_id = int(parts[2])
    owner_id = int(parts[3])

    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        service = GarageService(session, group_id)
        result = await service.sell_vehicle(user, vehicle_id)
        await session.commit()

        if result["success"]:
            text = (
                f"✅ Продано!\n\n"
                f"🚘 {result['vehicle_name']}\n"
                f"💰 Получено: ${result['price']}\n"
                f"💰 Баланс: ${user.money}"
            )
        else:
            text = "❌ Машина не найдена."

        vehicle_repo = VehicleRepository(session, group_id)
        vehicles = await vehicle_repo.get_by_user(user.id)
        await safe_edit(callback, text, reply_markup=get_garage_list(vehicles, owner_id))
        await callback.answer()
