import asyncio
import logging
from sqlalchemy import text
from app.db.session import engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def migrate_db():
    async with engine.begin() as conn:
        try:
            await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS bank_balance INTEGER NOT NULL DEFAULT 0"))
            logger.info("Added bank_balance column")
        except Exception as e:
            logger.error(f"Failed to add bank_balance: {e}")

        try:
            await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS last_daily TIMESTAMP WITH TIME ZONE"))
            logger.info("Added last_daily column")
        except Exception as e:
            logger.error(f"Failed to add last_daily: {e}")

        try:
            await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS username VARCHAR(255)"))
            logger.info("Added username column")
        except Exception as e:
            logger.error(f"Failed to add username: {e}")

if __name__ == "__main__":
    asyncio.run(migrate_db())