from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart

from app.db.session import async_session
from app.services.auth import AuthService
from app.repositories.user import UserRepository
from app.repositories.vehicle import VehicleRepository
from app.keyboards.main import get_main_menu, get_train_menu, get_back_button
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, group_id: int):
    if message.chat.type == "private":
        return
    async with async_session() as session:
        auth = AuthService(session, group_id)
        user, is_new = await auth.register_or_get(
            message.from_user.id,
            message.from_user.first_name or "Новичок",
            message.from_user.username,
        )

        if is_new:
            text = (
                f"Добро пожаловать в Crime Empire, {user.name}!\n"
                f"Ты начинаешь свой путь в криминальном мире.\n\n"
                f"💰 Деньги: ${user.money}\n"
                f"⚡ Энергия: {user.energy}\n"
                f"❤️ Здоровье: {user.health}\n\n"
                f"Напиши «меню» чтобы открыть меню:"
            )
        else:
            text = (
                f"С возвращением, {user.name}!\n\n"
                f"💰 Деньги: ${user.money}\n"
                f"⚡ Энергия: {user.energy}\n"
                f"❤️ Здоровье: ${user.health}\n\n"
                f"Напиши «меню» чтобы открыть меню:"
            )

        await message.answer(text)


@router.message(F.text.lower() == "меню")
async def cmd_menu(message: Message, group_id: int):
    if message.chat.type == "private":
        return
    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(message.from_user.id)
        if not user:
            await message.answer("Сначала напиши /start чтобы зарегистрироваться")
            return

        text = (
            f"👤 {user.name}\n\n"
            f"💰 Деньги: ${user.money}\n"
            f"⚡ Энергия: {user.energy}\n"
            f"❤️ Здоровье: ${user.health}\n"
            f"🚨 Розыск: {user.wanted_level}"
        )
        await message.answer(text, reply_markup=get_main_menu(message.from_user.id))


@router.callback_query(F.data.startswith("menu:main:"))
async def menu_main(callback: CallbackQuery, group_id: int):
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
            f"👤 {user.name}\n\n"
            f"💰 Деньги: ${user.money}\n"
            f"⚡ Энергия: {user.energy}\n"
            f"❤️ Здоровье: {user.health}\n"
            f"🚨 Розыск: {user.wanted_level}"
        )
        await safe_edit(callback, text, reply_markup=get_main_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("menu:profile:"))
async def menu_profile(callback: CallbackQuery, group_id: int):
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

        stats = await user_repo.get_stats(user.id)
        inventory = await user_repo.get_inventory(user.id)

        vehicle_repo = VehicleRepository(session, group_id)
        vehicles = await vehicle_repo.get_by_user(user.id)
        bonus_speed = sum(v.speed for v in vehicles)
        bonus_protection = sum(v.protection for v in vehicles)

        items = ", ".join(f"{i.item_type}:{i.item_id}" for i in inventory) if inventory else "Пусто"
        stats_text = ""
        if stats:
            stats_text = (
                f"\n\n📊 Статы:\n"
                f"💪 Сила: {stats.strength}\n"
                f"🏃 Ловкость: {stats.agility}\n"
                f"🧠 Интеллект: {stats.intellect}\n"
                f"🗣 Харизма: {stats.charisma}\n"
                f"🏋 Выносливость: {stats.stamina}"
            )

        vehicle_text = ""
        if vehicles:
            vehicle_text = f"\n\n🚗 Бонус машин:\n⚡ Скорость: +{bonus_speed}\n🛡 Защита: +{bonus_protection}"

        # Проверяем, если пользователь в розыске
        wanted_text = f"🚨 Розыск: {user.wanted_level}"
        if user.wanted_level > 0:
            wanted_text = f"🚨 {wanted_text} ⚠️ WANTED"

        text = (
            f"👤 {user.name}\n\n"
            f"💰 Деньги: ${user.money}\n"
            f"⚡ Энергия: {user.energy}/100\n"
            f"❤️ Здоровье: {user.health}/100\n"
            f"{wanted_text}\n"
            f"🎒 Инвентарь: {items}"
            f"{stats_text}"
            f"{vehicle_text}"
        )

        # Создаем клавиатуру с кнопкой патруля
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        from aiogram.utils.keyboard import InlineKeyboardBuilder

        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="🚔 Патруль", callback_data=f"menu:patrol:{owner_id}")
        )
        builder.row(
            InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}")
        )

        await safe_edit(callback, text, reply_markup=builder.as_markup())
        await callback.answer()


@router.callback_query(F.data.startswith("menu:train:"))
async def menu_train(callback: CallbackQuery, group_id: int):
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

        stats = await user_repo.get_stats(user.id)
        stats_text = ""
        if stats:
            stats_text = (
                f"💪 Сила: {stats.strength}\n"
                f"🏃 Ловкость: {stats.agility}\n"
                f"🧠 Интеллект: {stats.intellect}\n"
                f"🗣 Харизма: {stats.charisma}\n"
                f"🏋 Выносливость: {stats.stamina}\n"
            )

        text = (
            f"🏋 Тренировка\n\n"
            f"{stats_text}\n"
            f"💰 Стоимость: $50\n"
            f"⚡ Энергия: 10"
        )
        await safe_edit(callback, text, reply_markup=get_train_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("train:"))
async def train_stat(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    stat_name = parts[1]
    owner_id = int(parts[2])
    if not await check_owner(callback, owner_id):
        return

    stat_map = {
        "strength": ("💪 Сила", "strength"),
        "agility": ("🏃 Ловкость", "agility"),
        "intellect": ("🧠 Интеллект", "intellect"),
        "stamina": ("🏋 Выносливость", "stamina"),
        "charisma": ("🗣 Харизма", "charisma"),
    }

    if stat_name not in stat_map:
        await callback.answer("Неизвестный стат")
        return

    display_name, attr = stat_map[stat_name]

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        if user.energy < 10:
            await callback.answer("Недостаточно энергии!", show_alert=True)
            return

        if user.money < 50:
            await callback.answer("Недостаточно денег!", show_alert=True)
            return

        stats = await user_repo.get_stats(user.id)
        if not stats:
            await callback.answer("Статы не найдены!", show_alert=True)
            return

        user.energy -= 10
        user.money -= 50
        current = getattr(stats, attr)
        setattr(stats, attr, current + 1)

        await user_repo.update(user)
        await user_repo.update_stats(stats)
        await session.commit()

        text = (
            f"{display_name} увеличена!\n\n"
            f"💪 Сила: {stats.strength}\n"
            f"🏃 Ловкость: {stats.agility}\n"
            f"🧠 Интеллект: {stats.intellect}\n"
            f"🗣 Харизма: {stats.charisma}\n"
            f"🏋 Выносливость: {stats.stamina}\n\n"
            f"💰 Деньги: ${user.money}\n"
            f"⚡ Энергия: {user.energy}/100"
        )
        await safe_edit(callback, text, reply_markup=get_train_menu(owner_id))
        await callback.answer()
