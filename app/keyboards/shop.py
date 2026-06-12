from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.services.shop import SHOP_CATALOG


def get_shop_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for name, info in SHOP_CATALOG.items():
        price = info["price"]
        if info["type"] == "weapon":
            bonus = f"+{info['crime_bonus']}% к преступлениям"
        elif info["type"] == "armor":
            bonus = f"+{info['health_bonus']}❤️"
        elif info["type"] == "consumable":
            bonus = f"+{info['heal']}❤️ (расходуемый)"
        else:
            bonus = ""
        text = f"🔫 {name} — ${price} ({bonus})"
        builder.row(
            InlineKeyboardButton(
                text=text,
                callback_data=f"shop:buy:{name}:{owner_id}",
            )
        )

    builder.row(
        InlineKeyboardButton(text="🎒 Инвентарь", callback_data=f"shop:inventory:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()


def get_item_buy(item_name: str, owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Купить", callback_data=f"shop:buy:{item_name}:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:shop:{owner_id}"),
    )
    return builder.as_markup()


def get_inventory_list(items: list[dict], owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    if not items:
        builder.row(
            InlineKeyboardButton(text="🎒 Инвентарь пуст", callback_data=f"shop:inventory:{owner_id}"),
        )
    else:
        for inv in items:
            name = inv["item_id"]
            item_type = inv["item_type"]
            if item_type == "weapon":
                text = f"🔫 {name} (+{inv['crime_bonus']}%)"
            elif item_type == "armor":
                text = f"🛡 {name} (+{inv['health_bonus']}❤️)"
            elif item_type == "consumable":
                text = f"💊 {name} (+{inv['heal']}❤️)"
            else:
                text = f"📦 {name}"

            if item_type == "consumable":
                builder.row(
                    InlineKeyboardButton(
                        text=text,
                        callback_data=f"shop:use:{name}:{owner_id}",
                    )
                )
            else:
                builder.row(
                    InlineKeyboardButton(text=text, callback_data=f"shop:inventory:{owner_id}")
                )

    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:shop:{owner_id}"),
    )
    return builder.as_markup()
