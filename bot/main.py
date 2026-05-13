import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from bot.config import config
from bot.database.db import init_db
from bot.utils.logger import logger
from bot.services.scheduler import setup_scheduler

from bot.handlers.client import router as client_router
from bot.handlers.booking import router as booking_router
from bot.handlers.admin import router as admin_router

from aiogram.client.default import DefaultBotProperties
from bot.database.db import engine

async def on_startup(dispatcher: Dispatcher, bot: Bot):
    logger.info("Starting up... Initializing DB.")
    await init_db()

async def on_shutdown(dispatcher: Dispatcher, bot: Bot):
    logger.info("Shutting down... Disposing DB engine.")
    await engine.dispose()

async def main():
    logger.info("Starting bot...")

    # Initialize Bot and Dispatcher
    # Use parse_mode=None globally as per memory guidelines
    bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=None))
    dp = Dispatcher(storage=MemoryStorage())

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Include routers
    dp.include_router(admin_router)
    dp.include_router(booking_router)
    dp.include_router(client_router)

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
