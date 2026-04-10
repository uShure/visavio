import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from bot.config import config
from bot.database.db import init_db
from bot.utils.logger import logger
from bot.services.scheduler import setup_scheduler

from bot.handlers.client import router as client_router
from bot.handlers.booking import router as booking_router
from bot.handlers.admin import router as admin_router

async def main():
    logger.info("Starting bot...")

    # Initialize DB
    await init_db()

    # Initialize Bot with DefaultBotProperties(parse_mode=ParseMode.MARKDOWN_V2) and Dispatcher
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN_V2)
    )
    dp = Dispatcher(storage=MemoryStorage())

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
