"""
Shared test fixtures for all tests.
"""
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.db.base import Base
from app.config import settings

# Use the same database URL from settings (assumes Docker DB is running)
TEST_DATABASE_URL = settings.DATABASE_URL


@pytest_asyncio.fixture(scope="function")
async def db_session():
    """Create a new database session for each test with rollback."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        async with session.begin():
            yield session
            await session.rollback()
    
    await engine.dispose()
