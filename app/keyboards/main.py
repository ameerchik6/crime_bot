from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_main_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="👤 Профиль", callback_data=f"menu:profile:{owner_id}"),
        InlineKeyboardButton(text="🚔 Патруль", callback_data=f"menu:patrol:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔪 Преступления", callback_data=f"menu:crime:{owner_id}"),
        InlineKeyboardButton(text="🏙️ Бизнес", callback_data=f"menu:business:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🏎️ Гараж", callback_data=f"menu:garage:{owner_id}"),
        InlineKeyboardButton(text="🔫 Магазин", callback_data=f"menu:shop:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="💪 Тренировка", callback_data=f"menu:train:{owner_id}"),
        InlineKeyboardButton(text="📁 Банк", callback_data=f"menu:bank:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="💼 Работа", callback_data=f"menu:job:{owner_id}"),
        InlineKeyboardButton(text="🎁 Бонус", callback_data=f"menu:daily:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🎰 Казино", callback_data=f"menu:casino:{owner_id}"),
        InlineKeyboardButton(text="⚔️ PvP", callback_data=f"menu:pvp:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="❓ Помощь", callback_data=f"menu:help:{owner_id}")
    )
    return builder.as_markup()


def get_crime_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔪 Карманная кража", callback_data=f"crime:pickpocket:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="💰 Ограбление магазина", callback_data=f"crime:robbery:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()


def get_back_button(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()


def get_train_menu(owner_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💪 Сила", callback_data=f"train:strength:{owner_id}"),
        InlineKeyboardButton(text="🏃 Ловкость", callback_data=f"train:agility:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🧠 Интеллект", callback_data=f"train:intellect:{owner_id}"),
        InlineKeyboardButton(text="🏋 Выносливость", callback_data=f"train:stamina:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🗣 Харизма", callback_data=f"train:charisma:{owner_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data=f"menu:main:{owner_id}"),
    )
    return builder.as_markup()
