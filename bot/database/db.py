from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from bot.config import config

# Create async engine
engine = create_async_engine(config.DB_URL, echo=False)

# Create async sessionmaker
async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def init_db():
    from bot.database.models import Base
    async with engine.begin() as conn:
        # For MVP using SQLite, we create all tables here.
        # In a production setting with PostgreSQL, alembic migrations should be used.
        await conn.run_sync(Base.metadata.create_all)

