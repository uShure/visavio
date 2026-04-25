import asyncio
from bot.database.db import init_db
from bot.database.models import User, Appointment, AIContext, Schedule
from bot.config import config

async def test():
    print("Testing init_db...")
    await init_db()
    print("DB initialized successfully.")
    print("ADMIN_IDS property returns:", config.admin_ids_list)

asyncio.run(test())
