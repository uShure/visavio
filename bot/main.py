import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from bot.config import config
from bot.database.engine import init_models, close_db

# Initialize logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def on_startup(bot: Bot):
    """Actions to perform on bot startup."""
    logger.info("Starting up bot...")
    await init_models()
    logger.info("Database initialized.")

async def on_shutdown(bot: Bot):
    """Actions to perform on bot shutdown."""
    logger.info("Shutting down bot...")
    await close_db()
    logger.info("Database connections closed.")

async def main():
    """Main application entry point."""
    bot = Bot(
        token=config.bot_token.get_secret_value(),
        # Avoid ParseMode.MARKDOWN_V2 globally as per memory guidelines.
        default=DefaultBotProperties(parse_mode=None)
    )

    dp = Dispatcher()

    # Register lifecycle hooks
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Note: Routers for handlers will be included here later

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
