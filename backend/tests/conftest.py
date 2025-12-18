"""
File: backend/tests/conftest.py
Description: Pytest fixtures for testing infrastructure including test database, test user, and test client

This module provides shared fixtures for all tests:
- Test database with async support
- Test user creation
- FastAPI TestClient for API testing
- Database session management
"""

import asyncio
from typing import AsyncGenerator, Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker

# Fixture scope configuration
pytest_plugins = []


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_database_url() -> str:
    """
    Provide test database URL.

    Returns test-specific database URL to avoid modifying production data.
    In CI/CD, this should use environment variables.
    """
    # Use in-memory SQLite for tests (fast and isolated)
    return "sqlite+aiosqlite:///:memory:"

    # Alternative: Use separate PostgreSQL test database
    # return "postgresql+asyncpg://user:password@localhost:5432/studyflow_test"


@pytest.fixture(scope="session")
async def test_engine(test_database_url: str):
    """
    Create async database engine for testing.

    Creates tables before tests and drops them after.
    """
    engine = create_async_engine(
        test_database_url,
        echo=False,  # Set to True for SQL query debugging
        future=True,
    )

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    yield engine

    # Drop all tables after tests
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)

    await engine.dispose()


@pytest.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    Provide database session for each test.

    Each test gets a fresh session with automatic rollback after completion.
    This ensures test isolation.
    """
    async_session = sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def test_user_data() -> dict:
    """
    Provide test user data.

    Returns dictionary with user fields for creating test users.
    """
    return {
        "email": "test@example.com",
        "password": "TestPassword123!",
        "is_active": True,
        "is_verified": True,
    }


@pytest.fixture
async def test_user(db_session: AsyncSession, test_user_data: dict):
    """
    Create and return a test user.

    This fixture will be implemented once the User model is created in Phase 3.
    For now, it provides the structure needed.
    """
    # TODO: Implement after User model is created (T042)
    # from app.models.user import User
    # from app.security import hash_password
    #
    # user = User(
    #     email=test_user_data["email"],
    #     hashed_password=hash_password(test_user_data["password"]),
    #     is_active=test_user_data["is_active"],
    #     is_verified=test_user_data["is_verified"],
    # )
    # db_session.add(user)
    # await db_session.commit()
    # await db_session.refresh(user)
    # return user

    return None  # Placeholder until User model exists


@pytest.fixture
def client(test_engine) -> Generator:
    """
    Provide FastAPI TestClient.

    This fixture will be implemented once the FastAPI app is created.
    """
    # TODO: Implement after FastAPI app is created (T016)
    # from app.main import app
    # from app.dependencies import get_db
    #
    # async def override_get_db():
    #     async with AsyncSession(test_engine) as session:
    #         yield session
    #
    # app.dependency_overrides[get_db] = override_get_db
    #
    # with TestClient(app) as test_client:
    #     yield test_client
    #
    # app.dependency_overrides.clear()

    return None  # Placeholder until FastAPI app exists


@pytest.fixture
def authenticated_client(client, test_user):
    """
    Provide authenticated TestClient with JWT token.

    This fixture will be implemented once authentication is ready.
    """
    # TODO: Implement after auth router is created (T046)
    # from app.security import create_access_token
    #
    # token = create_access_token(data={"sub": test_user.id})
    # client.headers = {
    #     **client.headers,
    #     "Authorization": f"Bearer {token}",
    # }
    # return client

    return None  # Placeholder until auth is implemented


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line("markers", "unit: mark test as a unit test")
    config.addinivalue_line("markers", "integration: mark test as an integration test")
    config.addinivalue_line("markers", "contract: mark test as a contract test")
    config.addinivalue_line("markers", "slow: mark test as slow running")
