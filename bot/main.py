import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.config import config
from bot.database.db import init_db, engine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)
logger = logging.getLogger(__name__)

async def main():
    # Initialize database
    await init_db()

    # Initialize Bot and Dispatcher
    # Note: Global parse_mode is not set here to avoid breaking AI messages
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()

    # Initialize Scheduler
    scheduler = AsyncIOScheduler()
    scheduler.start()

    # Include routers (to be added later)
    # dp.include_router(...)

    # Database connection teardown hook
    @dp.shutdown()
    async def on_shutdown():
        logger.info("Shutting down database connection...")
        await engine.dispose()
        logger.info("Database connection closed.")

    logger.info("Starting bot...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
