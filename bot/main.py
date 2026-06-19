import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.utils.config import config
from bot.database.db import init_db, engine

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Bot and Dispatcher
bot = Bot(
    token=config.BOT_TOKEN,
    # Do not set ParseMode.MARKDOWN_V2 globally to avoid breaking arbitrary static strings
    # default=DefaultBotProperties(parse_mode="MarkdownV2")
)
dp = Dispatcher()

# Initialize Scheduler
scheduler = AsyncIOScheduler()

async def on_startup():
    logger.info("Starting up the bot...")
    await init_db()

    # Start the APScheduler
    scheduler.start()
    logger.info("Bot started successfully.")

async def on_shutdown():
    logger.info("Shutting down the bot...")

    # Stop the APScheduler
    scheduler.shutdown(wait=False)

    # Close the bot session
    await bot.session.close()

    # Dispose of the database engine to clean up connections
    await engine.dispose()
    logger.info("Bot shut down successfully.")

async def main():
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # In a full app, register routers here
    # dp.include_router(some_router)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error while running the bot: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped manually by user.")
