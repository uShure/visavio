import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from bot.config import config
from bot.database.db import engine, init_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting bot...")

    # Initialize bot and dispatcher
    bot = Bot(token=config.bot_token)
    dp = Dispatcher(storage=MemoryStorage())

    # Initialize database
    await init_db()

    # Register shutdown hook for database cleanup
    dp.shutdown.register(on_shutdown)

    try:
        # Start polling
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

async def on_shutdown(dispatcher: Dispatcher):
    logger.info("Disposing database engine...")
    await engine.dispose()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped!")
