import asyncio
import logging
from aiogram import Bot, Dispatcher
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from bot.config import config
from bot.database.db import engine, init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize APScheduler
scheduler = AsyncIOScheduler(timezone="UTC")

async def on_startup():
    logger.info("Initializing database...")
    await init_db()
    logger.info("Starting scheduler...")
    scheduler.start()
    logger.info("Bot started successfully.")

async def on_shutdown():
    logger.info("Shutting down bot...")
    scheduler.shutdown()
    await engine.dispose()
    logger.info("Database connection closed.")

async def main():
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Normally handlers would be included here:
    # dp.include_router(client_router)
    # dp.include_router(admin_router)

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
