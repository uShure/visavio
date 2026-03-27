import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from bot.config import config
from bot.database.engine import init_models
import logging

from bot.handlers.client import router as client_router
from bot.handlers.booking import router as booking_router
from bot.handlers.admin import router as admin_router

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting bot...")

    # Initialize database
    await init_models()

    # Initialize Bot and Dispatcher
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN_V2)
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Include routers
    dp.include_router(admin_router)
    dp.include_router(booking_router)
    dp.include_router(client_router)

    # Setup scheduler (assume setup_scheduler initializes APScheduler)
    try:
        from bot.services.scheduler import setup_scheduler
        setup_scheduler(bot)
    except ImportError:
        pass

    try:
        # Delete webhook and start polling
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
