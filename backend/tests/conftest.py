"""Pytest configuration — shared fixtures for backend tests.

Tests run against Docker PostgreSQL (port 5433).
Engine is created per-test to avoid asyncpg event-loop binding issues.
"""

from typing import AsyncGenerator
from contextlib import asynccontextmanager

import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.db.base import Base

TEST_DATABASE_URL = "postgresql+asyncpg://smartphoto:test123@localhost:5433/smartphoto_test"


@pytest_asyncio.fixture
async def db_engine():
    """Create a fresh engine per test (avoids asyncpg event-loop issues)."""
    # Import models so they register with Base.metadata BEFORE create_all
    import app.models.user  # noqa: F401
    import app.models.edit_session  # noqa: F401
    import app.models.edit_step  # noqa: F401

    engine = create_async_engine(TEST_DATABASE_URL, echo=False, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db(db_engine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_engine) -> AsyncGenerator[AsyncClient, None]:
    from app.db.session import get_db
    from app.main import app

    session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with session_factory() as session:
            yield session

    @asynccontextmanager
    async def test_lifespan(app):
        yield

    app.dependency_overrides[get_db] = override_get_db
    app.router.lifespan_context = test_lifespan

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
