from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_bank_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💵 Положить", callback_data=f"bank:open_deposit:{owner_id}"),
        InlineKeyboardButton(text="🏧 Снять", callback_data=f"bank:open_withdraw:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()


def get_deposit_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="$100", callback_data=f"bank:deposit:100:{owner_id}"),
        InlineKeyboardButton(text="$500", callback_data=f"bank:deposit:500:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="$1000", callback_data=f"bank:deposit:1000:{owner_id}"),
        InlineKeyboardButton(text="💰 Всё", callback_data=f"bank:deposit:all:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:bank:{owner_id}"),
    )
    return builder.as_markup()


def get_withdraw_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="$100", callback_data=f"bank:withdraw:100:{owner_id}"),
        InlineKeyboardButton(text="$500", callback_data=f"bank:withdraw:500:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="$1000", callback_data=f"bank:withdraw:1000:{owner_id}"),
        InlineKeyboardButton(text="💰 Всё", callback_data=f"bank:withdraw:all:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:bank:{owner_id}"),
    )
    return builder.as_markup()
