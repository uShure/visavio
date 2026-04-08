import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.config import config
from bot.database.db import init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

async def main():
    # Initialize DB
    logger.info("Initializing database...")
    await init_db()

    # Initialize bot and dispatcher
    logger.info("Initializing bot...")
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN_V2)
    )
    dp = Dispatcher()

    # Initialize scheduler
    logger.info("Initializing APScheduler...")
    scheduler = AsyncIOScheduler(timezone=config.timezone)

    from bot.services.scheduler import check_reminders
    # Add scheduled job to check reminders every 10 minutes
    scheduler.add_job(check_reminders, 'interval', minutes=10, args=[bot])
    scheduler.start()

    # Pass scheduler and bot to dispatcher data to access them in handlers/services
    dp["scheduler"] = scheduler

    # Register routers
    from bot.handlers.client import router as client_router
    from bot.handlers.admin import router as admin_router
    dp.include_router(client_router)
    dp.include_router(admin_router)

    # Start polling
    logger.info("Starting bot polling...")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        logger.info("Shutting down...")
        scheduler.shutdown()
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped by user.")
