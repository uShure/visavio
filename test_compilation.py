import sys
import os
os.environ["BOT_TOKEN"] = "mock"
os.environ["ADMIN_IDS"] = "123,456"
os.environ["OPENROUTER_API_KEY"] = "mock"

try:
    import bot.main
    import bot.config
    import bot.database.db
    import bot.database.models
    import bot.database.crud
    import bot.handlers.admin
    import bot.handlers.client
    import bot.handlers.booking
    import bot.services.scheduler
    import bot.services.ai
    print("All modules imported successfully.")
except Exception as e:
    print(f"Compilation error: {e}")
    sys.exit(1)
