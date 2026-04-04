from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from bot.config import config
from bot.database.models import Base

# Create async engine
engine = create_async_engine(
    config.database_url,
    echo=False,
)

# Create session factory
async_session = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def init_db():
    async with engine.begin() as conn:
        # For MVP, we simply create all tables
        # In production, use Alembic for migrations
        await conn.run_sync(Base.metadata.create_all)
