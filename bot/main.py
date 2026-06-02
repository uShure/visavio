import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from bot.config import config
from bot.database.db import init_db, engine
from bot.utils.logger import logger
from bot.services.scheduler import setup_scheduler

from bot.handlers.client import router as client_router
from bot.handlers.booking import router as booking_router
from bot.handlers.admin import router as admin_router

async def on_shutdown(dispatcher: Dispatcher, bot: Bot):
    logger.info("Disposing database engine...")
    await engine.dispose()
    logger.info("Shutdown complete.")

async def main():
    logger.info("Starting bot...")

    # Initialize DB
    await init_db()

    # Initialize Bot and Dispatcher
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Include routers
    dp.include_router(admin_router)
    dp.include_router(booking_router)
    dp.include_router(client_router)

    # Register shutdown hook
    dp.shutdown.register(on_shutdown)

    # Setup scheduler
    setup_scheduler(bot)

    # Delete webhook and start polling
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
    except Exception as e:
        logger.error(f"Fatal error during bot execution: {e}")
