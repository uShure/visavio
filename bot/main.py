import asyncio
import logging
from aiogram import Bot, Dispatcher
from bot.utils.config import config
from bot.database.db import engine, init_db

logger = logging.getLogger(__name__)

async def on_startup(bot: Bot, dispatcher: Dispatcher):
    logger.info("Starting bot...")
    await init_db()
    logger.info("Database initialized.")

async def on_shutdown(bot: Bot, dispatcher: Dispatcher):
    logger.info("Shutting down bot...")
    await engine.dispose()
    logger.info("Database engine disposed.")

async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    )

    bot = Bot(token=config.bot_token)
    dp = Dispatcher()

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # We will register routers here in the future

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error starting bot: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
