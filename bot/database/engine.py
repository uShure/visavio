import asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncEngine, AsyncSession
from bot.config import config
from bot.database.models import Base

engine: AsyncEngine = create_async_engine(
    config.db_url,
    echo=False,  # Set to True for SQL query logging
)

async_session: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

async def init_models() -> None:
    """Initialize database tables."""
    async with engine.begin() as conn:
        # For MVP, drop and create all (be careful in production!)
        # await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

async def close_db() -> None:
    """Close the database engine."""
    await engine.dispose()
