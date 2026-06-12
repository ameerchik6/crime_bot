import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from app.config import settings
from app.middlewares.group_context import GroupContextMiddleware
from app.middlewares.auto_register import AutoRegisterMiddleware
from app.handlers import (
    profile, crime, pvp, business, garage,
    casino, daily, bank, job, shop, patrol, help, commands
)
from app.db.base import Base
from app.db.session import engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")


async def main():
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    dp.message.middleware(GroupContextMiddleware())
    dp.callback_query.middleware(GroupContextMiddleware())

    # Порядок регистрации важен для обработки callback_data
    dp.include_router(help.router)
    dp.include_router(commands.router) # Текстовые команды (включая !ограбить, !напасть)
    dp.include_router(profile.router)
    dp.include_router(crime.router)
    dp.include_router(pvp.router)
    dp.include_router(business.router)
    dp.include_router(garage.router)
    dp.include_router(casino.router)
    dp.include_router(daily.router)
    dp.include_router(bank.router)
    dp.include_router(job.router)
    dp.include_router(shop.router)
    dp.include_router(patrol.router)

    dp.startup.register(on_startup)

    logger.info("Starting Crime Empire bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
