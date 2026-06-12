from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from app.keyboards.main import get_main_menu
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.message(Command("help"))
async def cmd_help(message: Message):
    await _send_help(message.from_user.id, message.answer)


async def _send_help(owner_id: int, send_func):
    text = (
        "🌐 **Crime Empire** — текстовая MMORPG в Telegram.\n\n"
        "🎯 **Цель:** Зарабатывайте деньги, покупайте машины и бизнесы, "
        "сражайтесь с игроками и захватывайте территории.\n\n"
        "📋 **Основные команды:**\n"
        "/start - Регистрация\n"
        "/me - Твой профиль\n"
        "/help - Эта справка\n"
        "!меню - Открыть меню\n"
        "!патруль - Повысить розыск (опасно)\n"
        "!ограбить @username - Ограбить игрока\n"
        "!напасть @username - Атаковать игрока\n\n"
        "⚔️ **Бои через реплай:**\n"
        "Ответьте на сообщение игрока командой `!напасть` или `!ограбить` —\n"
        "атака будет направлена на того, кому вы ответили.\n\n"
        "💡 **Советы:**\n"
        "- Покупка оружия в магазине повышает шанс успеха преступлений.\n"
        "- Лучшие машины дают бонус в PvP.\n"
        "- Работа приносит стабильный доход.\n"
        "- Банк хранит деньги в безопасности.\n"
        "- Казино — шанс быстро разбогатеть (или потерять всё)."
    )
    await send_func(text, reply_markup=get_main_menu(owner_id))


@router.message(F.text == "!меню")
async def menu_command(message: Message):
    await cmd_help(message)


@router.callback_query(F.data.startswith("menu:help:"))
async def menu_help_callback(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    owner_id = int(parts[2])
    if not await check_owner(callback, owner_id):
        return

    text = (
        "🌐 **Crime Empire** — текстовая MMORPG в Telegram.\n\n"
        "🎯 **Цель:** Зарабатывайте деньги, покупайте машины и бизнесы, "
        "сражайтесь с игроками и захватывайте территории.\n\n"
        "📋 **Основные команды:**\n"
        "/start - Регистрация\n"
        "/me - Твой профиль\n"
        "/help - Эта справка\n"
        "!меню - Открыть меню\n"
        "!патруль - Повысить розыск (опасно)\n"
        "!ограбить @username - Ограбить игрока\n"
        "!напасть @username - Атаковать игрока\n\n"
        "⚔️ **Бои через реплай:**\n"
        "Ответьте на сообщение игрока командой `!напасть` или `!ограбить` —\n"
        "атака будет направлена на того, кому вы ответили.\n\n"
        "💡 **Советы:**\n"
        "- Покупка оружия в магазине повышает шанс успеха преступлений.\n"
        "- Лучшие машины дают бонус в PvP.\n"
        "- Работа приносит стабильный доход.\n"
        "- Банк хранит деньги в безопасности.\n"
        "- Казино — шанс быстро разбогатеть (или потерять всё)."
    )
    await safe_edit(callback, text, reply_markup=get_main_menu(owner_id))
    await callback.answer()
