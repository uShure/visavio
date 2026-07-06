from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from bot.database.models import Base
from bot.utils.config import config

engine = create_async_engine(
    config.db_url,
    echo=False,
    future=True
)

async_session_maker = async_sessionmaker(
    engine, expire_on_commit=False
)

async def init_db():
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
