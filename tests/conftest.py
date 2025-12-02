"""Shared test fixtures for all tests.
"""
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text
from app.db.base import Base
from app.config import settings

# Use separate test database - NEVER use dev database for tests!
TEST_DATABASE_URL = settings.DATABASE_URL.rsplit('/', 1)[0] + '/yama_test'


@pytest.fixture(scope="function")
async def db_session():
    """Create a new database session for each test."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Clean up tables before test
        await session.execute(text("TRUNCATE TABLE users CASCADE"))
        await session.commit()
        yield session

        # # Clean up tables after test
        # await session.execute(text("TRUNCATE TABLE users CASCADE"))
        # await session.commit()
    
    await engine.dispose()
