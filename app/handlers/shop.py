from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db.session import async_session
from app.repositories.user import UserRepository
from app.services.shop import ShopService, SHOP_CATALOG
from app.keyboards.shop import get_shop_menu, get_inventory_list
from app.keyboards.main import get_main_menu
from app.utils.owner_check import check_owner
from app.utils.safe_edit import safe_edit

router = Router()


@router.callback_query(F.data.startswith("menu:shop:"))
async def menu_shop(callback: CallbackQuery, group_id: int):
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
            f"🛒 Магазин оружия\n\n"
            f"💰 Баланс: ${user.money}\n\n"
            f"Выбери предмет:"
        )
        await safe_edit(callback, text, reply_markup=get_shop_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^shop:buy:[^:]+:\d+$"))
async def shop_buy(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    item_name = parts[2]
    owner_id = int(parts[3])
    if not await check_owner(callback, owner_id):
        return

    if item_name not in SHOP_CATALOG:
        await callback.answer("Неизвестный предмет!", show_alert=True)
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        shop = ShopService()
        result = await shop.buy_item(user, item_name, session, group_id)
        await session.commit()

        if result["success"]:
            text = (
                f"✅ Ты купил {item_name} за ${result['price']}!\n\n"
                f"💰 Баланс: ${user.money}"
            )
        elif result["reason"] == "no_money":
            price = SHOP_CATALOG[item_name]["price"]
            text = (
                f"❌ Недостаточно денег!\n\n"
                f"💰 Нужно: ${price}\n"
                f"💰 У тебя: ${user.money}"
            )
        else:
            text = "❌ Ошибка покупки"

        await safe_edit(callback, text, reply_markup=get_shop_menu(owner_id))
        await callback.answer()


@router.callback_query(F.data.startswith("shop:inventory:"))
async def shop_inventory(callback: CallbackQuery, group_id: int):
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

        shop = ShopService()
        items = await shop.get_inventory(user.id, session, group_id)
        crime_bonus = await shop.get_crime_bonus(user.id, session, group_id)

        if items:
            items_text = "\n".join(
                f"• {i['item_id']} ({i['item_type']})"
                for i in items
            )
        else:
            items_text = "Пусто"

        text = (
            f"🎒 Инвентарь\n\n"
            f"{items_text}\n\n"
            f"🔪 Бонус к преступлениям: +{crime_bonus}%"
        )
        await safe_edit(callback, text, reply_markup=get_inventory_list(items, owner_id))
        await callback.answer()


@router.callback_query(F.data.regexp(r"^shop:use:[^:]+:\d+$"))
async def shop_use(callback: CallbackQuery, group_id: int):
    parts = callback.data.split(":")
    item_name = parts[2]
    owner_id = int(parts[3])
    if not await check_owner(callback, owner_id):
        return

    async with async_session() as session:
        user_repo = UserRepository(session, group_id)
        user = await user_repo.get_by_telegram_id(owner_id)
        if not user:
            await callback.answer("Сначала зарегистрируйся через /start")
            return

        shop = ShopService()
        result = await shop.use_item(user, item_name, session, group_id)
        await session.commit()

        if result["success"]:
            text = (
                f"✅ Ты использовал {item_name}!\n\n"
                f"❤️ Здоровье: {user.health}/100 (+{result['healed']})"
            )
        elif result["reason"] == "not_found":
            text = f"❌ У тебя нет {item_name}!"
        elif result["reason"] == "not_usable":
            text = "❌ Этот предмет нельзя использовать!"
        else:
            text = "❌ Ошибка использования"

        items = await shop.get_inventory(user.id, session, group_id)
        await safe_edit(callback, text, reply_markup=get_inventory_list(items, owner_id))
        await callback.answer()
