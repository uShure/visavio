import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from bot.config import config
from bot.database.db import init_db, engine
from bot.utils.logger import logger
import logging

# Set up basic logger fallback for dev phase
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def on_shutdown(dispatcher: Dispatcher, bot: Bot):
    logger.info("Shutting down bot...")
    await engine.dispose()
    logger.info("Database connection closed.")

async def main():
    logger.info("Starting bot...")

    # Initialize DB
    await init_db()

    # Initialize Bot and Dispatcher
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Include routers when implemented
    # from bot.handlers.client import router as client_router
    # from bot.handlers.booking import router as booking_router
    # from bot.handlers.admin import router as admin_router
    # dp.include_router(admin_router)
    # dp.include_router(booking_router)
    # dp.include_router(client_router)

    # Setup scheduler when implemented
    # from bot.services.scheduler import setup_scheduler
    # setup_scheduler(bot)

    dp.startup.register(lambda _: logger.info("Bot is successfully started."))
    dp.shutdown.register(on_shutdown)

    # Delete webhook and start polling
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
