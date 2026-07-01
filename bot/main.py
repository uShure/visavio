import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode

from bot.config import config
from bot.database.db import engine, init_db
from bot.database.models import Base

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")
logger = logging.getLogger(__name__)

async def on_startup(bot: Bot, dispatcher: Dispatcher):
    logger.info("Starting bot setup...")
    await init_db(Base)
    logger.info("Database initialized.")

async def on_shutdown(bot: Bot, dispatcher: Dispatcher):
    logger.info("Shutting down...")
    await engine.dispose()
    logger.info("Database engine disposed.")

async def main():
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # We will register handlers/middlewares here

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error starting polling: {e}")

if __name__ == "__main__":
    asyncio.run(main())
