import logging
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from bot.config import config
from bot.database.models import Base

logger = logging.getLogger(__name__)

engine = create_async_engine(
    config.db_url,
    echo=False,
    future=True
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def init_models():
    """Initializes the database models (creates tables)."""
    async with engine.begin() as conn:
        # For production use Alembic migrations instead of create_all
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables verified/created.")

async def get_session() -> AsyncSession:
    """Dependency for getting async DB session."""
    async with AsyncSessionLocal() as session:
        yield session