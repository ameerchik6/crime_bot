from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_casino_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🎡 Рулетка", callback_data=f"casino:roulette:{owner_id}"),
        InlineKeyboardButton(text="🎰 Слоты", callback_data=f"casino:slots:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()


def get_roulette_bet(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="$10", callback_data=f"casino:roulette:bet:10:{owner_id}"),
        InlineKeyboardButton(text="$50", callback_data=f"casino:roulette:bet:50:{owner_id}"),
        InlineKeyboardButton(text="$100", callback_data=f"casino:roulette:bet:100:{owner_id}"),
        InlineKeyboardButton(text="$500", callback_data=f"casino:roulette:bet:500:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:casino:{owner_id}"),
    )
    return builder.as_markup()


def get_roulette_color(amount: int, owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=f"🔴 Красное (x2)", callback_data=f"casino:roulette:spin:red:{amount}:{owner_id}"),
        InlineKeyboardButton(text=f"⚫ Чёрное (x2)", callback_data=f"casino:roulette:spin:black:{amount}:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text=f"🟢 Зелёное (x14)", callback_data=f"casino:roulette:spin:green:{amount}:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"casino:roulette:{owner_id}"),
    )
    return builder.as_markup()


def get_slots_bet(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="$10", callback_data=f"casino:slots:spin:10:{owner_id}"),
        InlineKeyboardButton(text="$50", callback_data=f"casino:slots:spin:50:{owner_id}"),
        InlineKeyboardButton(text="$100", callback_data=f"casino:slots:spin:100:{owner_id}"),
        InlineKeyboardButton(text="$500", callback_data=f"casino:slots:spin:500:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:casino:{owner_id}"),
    )
    return builder.as_markup()
