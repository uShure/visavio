import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from bot.config import config
from bot.database.db import engine, init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

async def on_startup(bot: Bot, dispatcher: Dispatcher):
    logger.info("Initializing database...")
    await init_db()
    logger.info("Bot started successfully.")

async def on_shutdown(bot: Bot, dispatcher: Dispatcher):
    logger.info("Disposing database engine...")
    await engine.dispose()
    logger.info("Bot shut down successfully.")

async def main():
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=None)
    )
    dp = Dispatcher()

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # TODO: register handlers here

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error during polling: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped by user.")
