import re
from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy import select

from app.db.session import async_session
from app.models.user import User
from app.repositories.user import UserRepository
from app.repositories.rob_history import RobHistoryRepository
from app.services.pvp import PvPService
from app.services.auth import AuthService
from app.keyboards.main import get_main_menu

router = Router()
pvp_service = PvPService()


@router.message(F.text.regexp(r"^!ограбить"))
async def rob_player_command(message: Message, group_id: int):
    async with async_session() as session:
        # Auth check with registration
        auth_service = AuthService(session, group_id)
        sender, _ = await auth_service.register_or_get(
            message.from_user.id, message.from_user.full_name, message.from_user.username
        )
        if not sender:
            await message.answer("Сначала зарегистрируйся через /start")
            return

        if sender.energy < 25:
            await message.answer("⚡ Недостаточно энергии для ограбления (нужно 25)!")
            return

        # Определяем target по реплаю или по тексту
        target = None
        if message.reply_to_message:
            target_id = message.reply_to_message.from_user.id
            user_repo = UserRepository(session, group_id)
            target = await user_repo.get_by_telegram_id(target_id)
            if not target:
                await message.answer("Этот игрок ещё не зарегистрирован в игре. Попросите его написать /start")
                return
        else:
            match = re.match(r"^!ограбить @?(\w+)", message.text.lower())
            if not match:
                await message.answer("Используйте: `!ограбить @username` или ответьте на сообщение игрока `!ограбить`", parse_mode="Markdown")
                return
            target_name = match.group(1)
            user_repo = UserRepository(session, group_id)
            target = await user_repo.get_by_username(target_name)
            if not target:
                target = await user_repo.get_by_name(target_name)

        if not target:
            await message.answer("Игрок не найден. Убедитесь, что он зарегистрирован в этой группе.")
            return

        if target.id == sender.id:
            await message.answer("Нельзя грабить самого себя!")
            return

        # Robbery logic
        if target.money <= 0:
             await message.answer(f"❌ У {target.name} нет денег для ограбления.")
             return

        steal_amount = int(target.money * 0.15)  # 15%
        if steal_amount < 1:
            await message.answer("У игрока нет денег.")
            return

        target.money -= steal_amount
        sender.money += steal_amount
        sender.energy -= 25
        sender.wanted_level += 1
        
        await session.commit()

        await message.answer(
            f"💰 Вы ограбили {target.name} и украли ${steal_amount}!\n"
            f"🕵️ Розыск: {sender.wanted_level}\n"
            f"💰 Ваш баланс: ${sender.money}\n"
            f"⚡ Энергия: {sender.energy}/100",
            reply_markup=get_main_menu(message.from_user.id)
        )


@router.message(F.text.regexp(r"^!напасть"))
async def attack_player_command(message: Message, group_id: int):
    async with async_session() as session:
        # Auth check with registration
        auth_service = AuthService(session, group_id)
        sender, _ = await auth_service.register_or_get(
            message.from_user.id, message.from_user.full_name, message.from_user.username
        )
        if not sender:
            await message.answer("Сначала зарегистрируйся через /start")
            return

        if sender.energy < PvPService.ENERGY_COST:
            await message.answer(f"⚡ Недостаточно энергии для боя (нужно {PvPService.ENERGY_COST}).")
            return

        # Определяем target по реплаю или по тексту
        target = None
        if message.reply_to_message:
            target_id = message.reply_to_message.from_user.id
            user_repo = UserRepository(session, group_id)
            target = await user_repo.get_by_telegram_id(target_id)
            if not target:
                await message.answer("Этот игрок ещё не зарегистрирован в игре. Попросите его написать /start")
                return
        else:
            match = re.match(r"^!напасть @?(\w+)", message.text.lower())
            if not match:
                await message.answer("Используйте: `!напасть @username` или ответьте на сообщение игрока `!напасть`", parse_mode="Markdown")
                return
            target_name = match.group(1)
            user_repo = UserRepository(session, group_id)
            target = await user_repo.get_by_username(target_name)
            if not target:
                target = await user_repo.get_by_name(target_name)

        if not target:
            await message.answer("Игрок не найден. Убедитесь, что он зарегистрирован в этой группе.")
            return

        if target.id == sender.id:
            await message.answer("Нельзя атаковать самого себя!")
            return

        sender.energy -= PvPService.ENERGY_COST

        attacker_stats = await user_repo.get_stats(sender.id)
        defender_stats = await user_repo.get_stats(target.id)

        battle_result = await pvp_service.execute_battle(
            sender, target, attacker_stats, defender_stats, session, group_id
        )

        await session.commit()

        if not battle_result["success"]:
            if battle_result["reason"] == "no_energy":
                await message.answer("⚡ Недостаточно энергии для боя!")
            else:
                await message.answer("❌ Ошибка боя.")
            return

        if battle_result["winner_id"] == sender.id:
            await message.answer(
                f"⚔️ Вы победили {target.name} и получили ${battle_result['reward']}!\n"
                f"💰 Баланс: ${sender.money}\n"
                f"❤️ Здоровье: {sender.health}/100",
                reply_markup=get_main_menu(message.from_user.id)
            )
        elif battle_result["winner_id"] == target.id:
            await message.answer(
                f"💀 Вы проиграли {target.name}. Потеряно: ${battle_result['reward']}.\n"
                f"💰 Баланс: ${sender.money}\n"
                f"❤️ Здоровье: {sender.health}/100",
                reply_markup=get_main_menu(message.from_user.id)
            )
        else:
            await message.answer(
                f"🤝 Ничья с {target.name}!\n"
                f"💰 Баланс: ${sender.money}\n"
                f"❤️ Здоровье: {sender.health}/100",
                reply_markup=get_main_menu(message.from_user.id)
            )


@router.message(F.text == "!ограбить история")
async def rob_history_cmd(message: Message, group_id: int):
    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        current_user = await user_repo.get_by_telegram_id(message.from_user.id)
        if not current_user:
            await message.answer("Сначала зарегистрируйся через /start")
            return
            
        rob_repo = RobHistoryRepository(session, group_id)
        history = await rob_repo.get_history_for_user(current_user.id)
        
        if not history:
            await message.answer("📜 История ограблений пуста.")
            return
        
        lines = ["📜 Последние ограбления:\n"]
        for entry in history:
            if entry.attacker_id == current_user.id:
                # We were the attacker
                # Need to fetch victim name
                victim_result = await session.execute(
                    select(User).where(User.id == entry.victim_id)
                )
                victim = victim_result.scalar_one_or_none()
                victim_name = victim.name if victim else "???"
                status = "✅ Успех" if entry.success else "❌ Провал"
                lines.append(f"{status} vs {victim_name} | Сумма: ${entry.amount}")
            else:
                # We were the victim
                # Need to fetch attacker name
                attacker_result = await session.execute(
                    select(User).where(User.id == entry.attacker_id)
                )
                attacker = attacker_result.scalar_one_or_none()
                attacker_name = attacker.name if attacker else "???"
                status = "✅ Успех (тебя ограбили)" if entry.success else "❌ Провал (тебя пытались ограбить)"
                lines.append(f"{status} vs {attacker_name} | Сумма: ${entry.amount}")
        
        await message.answer("\n".join(lines))
