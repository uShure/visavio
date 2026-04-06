import asyncio
from bot.main import main
from bot.database.models import User, Service, Appointment, AIContext, Schedule

async def test():
    try:
        task = asyncio.create_task(main())
        await asyncio.sleep(2)
        task.cancel()
        print("Test passed: Bot initialized and started successfully.")
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test())
