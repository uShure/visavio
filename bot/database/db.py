from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from bot.config import config
from bot.database.models import Base
from bot.utils.logger import logger

engine = create_async_engine(config.DB_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

from bot.database.models import Schedule
from sqlalchemy import select

async def init_db():
    async with engine.begin() as conn:
        logger.info("Initializing database...")
        # For development only! In production, use Alembic for migrations.
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Database initialized.")

    # Initialize default schedule
    async with AsyncSessionLocal() as session:
        for i in range(7):
            stmt = select(Schedule).where(Schedule.day_of_week == i)
            result = await session.execute(stmt)
            if not result.scalar_one_or_none():
                # Make Saturday and Sunday non-working by default
                is_working = i < 5
                session.add(Schedule(day_of_week=i, is_working_day=is_working))
        await session.commit()

async def get_db_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session

async def dispose_db():
    logger.info("Disposing database engine...")
    await engine.dispose()
