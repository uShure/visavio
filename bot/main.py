import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.config import config
from bot.database.engine import init_db

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    # Initialize Database
    logger.info("Initializing database...")
    await init_db()

    # Initialize Bot with MarkdownV2 parse mode
    logger.info("Initializing bot...")
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN_V2)
    )

    # Initialize Dispatcher
    dp = Dispatcher()

    # Initialize APScheduler
    logger.info("Initializing scheduler...")
    scheduler = AsyncIOScheduler()
    scheduler.start()

    # TODO: Include routers here
    # dp.include_router(user.router)
    # dp.include_router(admin.router)

    # Start Polling
    logger.info("Starting bot polling...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped!")
