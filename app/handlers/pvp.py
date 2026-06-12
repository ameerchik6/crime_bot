from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select

from app.db.session import async_session
from app.models.user import User
from app.repositories.user import UserRepository
from app.repositories.battle import BattleRepository
from app.services.pvp import PvPService
from app.keyboards.pvp import get_pvp_menu, get_pvp_back
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()

pvp_service = PvPService()


class PvPBattleFSM(StatesGroup):
    waiting_for_battle = State()


@router.callback_query(F.data.startswith("menu:pvp:"))
async def menu_pvp(callback: CallbackQuery, group_id: int):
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
            f"⚔️ PvP Арена\n\n"
            f"⚡ Энергия: {user.energy}/100\n"
            f"💰 Баланс: ${user.money}\n\n"
            f"Выбери действие:"
        )
        await safe_edit(callback, text, reply_markup=get_pvp_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("pvp:find:"))
async def pvp_find(callback: CallbackQuery, group_id: int, state: FSMContext):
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

        if user.energy < PvPService.ENERGY_COST:
            text = "⚡ Недостаточно энергии для боя! Нужно 50 энергии."
            await safe_edit(callback, text, reply_markup=get_pvp_menu(owner_id))
            await callback.answer()
            return

        opponent = await pvp_service.find_opponent(user, session, group_id)
        if not opponent:
            text = "🕊 В этом квартале все стали мирными жителями. Некого грабить."
            await safe_edit(callback, text, reply_markup=get_pvp_menu(owner_id))
            await callback.answer()
            return

        opponent_stats = await user_repo.get_stats(opponent.id)

        stats_text = ""
        if opponent_stats:
            stats_text = (
                f"\n💪 Сила: {opponent_stats.strength}\n"
                f"🏃 Ловкость: {opponent_stats.agility}\n"
                f"🏋 Выносливость: {opponent_stats.stamina}"
            )

        text = (
            f"🎯 Противник найден!\n\n"
            f"👤 {opponent.name}\n"
            f"❤️ Здоровье: {opponent.health}/100\n"
            f"💰 Баланс: ${opponent.money}"
            f"{stats_text}\n\n"
            f"⚔️ Стоимость боя: 50⚡\n\n"
            f"Напиши «бой» чтобы атаковать"
        )

        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:pvp:{owner_id}"),
        )
        await safe_edit(callback, text, reply_markup=builder.as_markup())
        await state.set_state(PvPBattleFSM.waiting_for_battle)
        await state.update_data(
            opponent_id=opponent.id,
            owner_id=owner_id,
        )
        await callback.answer()


@router.message(PvPBattleFSM.waiting_for_battle, F.text)
async def pvp_battle_message(message: Message, group_id: int, state: FSMContext):
    data = await state.get_data()
    owner_id = data.get("owner_id")
    opponent_id = data.get("opponent_id")

    if not owner_id or not opponent_id:
        await state.clear()
        return

    if message.from_user.id != owner_id:
        return

    if message.text.lower().strip() not in ("бой", "атака", "attack"):
        return

    await state.clear()

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await message.answer("Сначала зарегистрируйся через /start")
            return

        if user.energy < PvPService.ENERGY_COST:
            await message.answer("⚡ Недостаточно энергии для боя!")
            return

        result = await session.execute(
            select(User).where(User.id == opponent_id, User.group_id == group_id)
        )
        opponent = result.scalar_one_or_none()
        if not opponent:
            await message.answer("🛡️ Нельзя атаковать мирных жителей! Ты кто, бандюган?")
            return

        attacker_stats = await user_repo.get_stats(user.id)
        defender_stats = await user_repo.get_stats(opponent.id)

        battle_result = await pvp_service.execute_battle(
            user, opponent, attacker_stats, defender_stats, session, group_id
        )
        await session.commit()

        if not battle_result["success"]:
            if battle_result["reason"] == "no_energy":
                await message.answer("⚡ Недостаточно энергии для боя!")
            else:
                await message.answer("❌ Ошибка боя.")
            return

        attacker_dmg = battle_result["attacker_damage"]
        defender_dmg = battle_result["defender_damage"]
        winner_id = battle_result["winner_id"]
        reward = battle_result["reward"]

        if winner_id == user.id:
            result_text = (
                f"🏆 ПОБЕДА!\n\n"
                f"⚔️ Твой урон: {attacker_dmg}\n"
                f"💥 Урон противника: {defender_dmg}\n\n"
                f"💰 Заработок: ${reward}\n"
                f"💰 Баланс: ${user.money}\n"
                f"❤️ Здоровье: {user.health}/100"
            )
        elif winner_id == opponent.id:
            result_text = (
                f"💀 ПОРАЖЕНИЕ!\n\n"
                f"⚔️ Твой урон: {attacker_dmg}\n"
                f"💥 Урон противника: {defender_dmg}\n\n"
                f"💸 Потеря: ${reward}\n"
                f"💰 Баланс: ${user.money}\n"
                f"❤️ Здоровье: {user.health}/100"
            )
        else:
            result_text = (
                f"🤝 НИЧЬЯ!\n\n"
                f"⚔️ Твой урон: {attacker_dmg}\n"
                f"💥 Урон противника: {defender_dmg}\n\n"
                f"💰 Баланс: ${user.money}\n"
                f"❤️ Здоровье: {user.health}/100"
            )

        await message.answer(result_text, reply_markup=get_pvp_back(owner_id))


@router.callback_query(F.data.startswith("pvp:history:"))
async def pvp_history(callback: CallbackQuery, group_id: int):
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

        battle_repo = BattleRepository(session, group_id)
        battles = await battle_repo.get_battles_for_user(user.id)

        if not battles:
            text = "📜 История боёв пуста."
            await safe_edit(callback, text, reply_markup=get_pvp_back(owner_id))
            await callback.answer()
            return

        lines = ["📜 Последние бои:\n"]
        for b in battles:
            if b.attacker_id == user.id:
                opponent_result = await session.execute(
                    select(User).where(User.id == b.defender_id)
                )
                opponent = opponent_result.scalar_one_or_none()
                opponent_name = opponent.name if opponent else "???"
                if b.winner_id == user.id:
                    status = "🏆 Победа"
                elif b.winner_id is None:
                    status = "🤝 Ничья"
                else:
                    status = "💀 Поражение"
                lines.append(f"{status} vs {opponent_name} | Урон: {b.attacker_damage} | ${b.reward}")
            else:
                opponent_result = await session.execute(
                    select(User).where(User.id == b.attacker_id)
                )
                opponent = opponent_result.scalar_one_or_none()
                opponent_name = opponent.name if opponent else "???"
                if b.winner_id == user.id:
                    status = "🏆 Победа"
                elif b.winner_id is None:
                    status = "🤝 Ничья"
                else:
                    status = "💀 Поражение"
                lines.append(f"{status} vs {opponent_name} | Урон: {b.defender_damage} | ${b.reward}")

        text = "\n".join(lines)
        await safe_edit(callback, text, reply_markup=get_pvp_back(owner_id))
        await callback.answer()
