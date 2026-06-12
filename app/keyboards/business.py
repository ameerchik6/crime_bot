from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.services.business import BUSINESS_CATALOG


def get_business_list(businesses: list, owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for b in businesses:
        builder.row(
            InlineKeyboardButton(
                text=f"🏢 {b.name} (Ур.{b.level}) — ${b.income_per_hour * b.level}/ч",
                callback_data=f"business:info:{b.id}:{owner_id}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="🛒 Купить бизнес", callback_data=f"business:catalog:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()


def get_business_catalog(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for name, info in BUSINESS_CATALOG.items():
        builder.row(
            InlineKeyboardButton(
                text=f"🏢 {name} — ${info['price']} (доход: ${info['income']}/ч)",
                callback_data=f"business:buy:{name}:{owner_id}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:business:{owner_id}"),
    )
    return builder.as_markup()


def get_business_actions(business_id: int, owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💰 Собрать доход", callback_data=f"business:collect:{business_id}:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="⬆️ Апгрейд", callback_data=f"business:upgrade:{business_id}:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:business:{owner_id}"),
    )
    return builder.as_markup()
