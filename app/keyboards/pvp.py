from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_pvp_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⚔️ Найти бой", callback_data=f"pvp:find:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="📜 История боёв", callback_data=f"pvp:history:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()


def get_pvp_back(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:pvp:{owner_id}"),
    )
    return builder.as_markup()
