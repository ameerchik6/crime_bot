from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_garage_list(vehicles: list, owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for v in vehicles:
        label = f"{v.model_name} | {v.plate}"
        builder.row(
            InlineKeyboardButton(text=label, callback_data=f"garage:info:{v.id}:{owner_id}")
        )
    builder.row(
        InlineKeyboardButton(text="🛒 Купить машину", callback_data=f"garage:catalog:{owner_id}")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()


def get_catalog_keyboard(owner_id: int) -> InlineKeyboardMarkup:
    from app.services.garage import CATALOG

    builder = InlineKeyboardBuilder()
    for name, info in CATALOG.items():
        label = f"{name} — ${info['price']} | 🏎 {info['speed']} | 🛡 {info['protection']}"
        builder.row(
            InlineKeyboardButton(text=label, callback_data=f"garage:buy:{name}:{owner_id}")
        )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:garage:{owner_id}"),
    )
    return builder.as_markup()


def get_vehicle_keyboard(vehicle_id: int, owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💰 Продать", callback_data=f"garage:sell:{vehicle_id}:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:garage:{owner_id}"),
    )
    return builder.as_markup()
