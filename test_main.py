import pytest
from bot.database.models import User, Base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

@pytest.mark.asyncio
async def test_database_init():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    AsyncSessionLocal = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with AsyncSessionLocal() as session:
        user = User(telegram_id=123, name="Test User")
        session.add(user)
        await session.commit()

    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        stmt = select(User).where(User.telegram_id == 123)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        assert user is not None
        assert user.name == "Test User"
