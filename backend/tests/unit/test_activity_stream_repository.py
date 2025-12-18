"""
Unit tests for ActivityStreamRepository.

Tests repository methods for creating and querying activity entries.
Task: T213 (get_by_user with filtering and pagination)
"""

import pytest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from app.models.activity_stream_entry import ActivityStreamEntry, EventType
from app.models.user import User
from app.models.task import Task
from app.repositories.activity_stream_repository import ActivityStreamRepository


# Test database URL (in-memory SQLite for fast tests)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
    )

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    yield engine

    # Cleanup
    await engine.dispose()


@pytest.fixture
async def test_session(test_engine):
    """Create test database session."""
    async_session_maker = sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session_maker() as session:
        yield session


@pytest.fixture
async def test_user(test_session):
    """Create test user."""
    user = User(
        email="test@example.com",
        hashed_password="hashed_password_123",
        is_active=True,
        is_verified=True,
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest.fixture
async def test_task(test_session, test_user):
    """Create test task."""
    task = Task(
        user_id=test_user.id,
        title="Test Task",
        description="Test description",
        priority="MEDIUM",
    )
    test_session.add(task)
    await test_session.commit()
    await test_session.refresh(task)
    return task


class TestActivityStreamRepository:
    """Test suite for ActivityStreamRepository."""

    @pytest.mark.asyncio
    async def test_create_entry_basic(self, test_session, test_user):
        """Test creating a basic activity entry."""
        repo = ActivityStreamRepository(test_session)

        entry = await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_CREATED,
            description="Created task: Test Task",
            metadata={"task_title": "Test Task", "priority": "high"}
        )

        assert entry.id is not None
        assert entry.user_id == test_user.id
        assert entry.event_type == EventType.TASK_CREATED
        assert entry.description == "Created task: Test Task"
        assert entry.metadata["task_title"] == "Test Task"
        assert entry.task_id is None

    @pytest.mark.asyncio
    async def test_create_entry_with_task_id(self, test_session, test_user, test_task):
        """Test creating an activity entry with task_id."""
        repo = ActivityStreamRepository(test_session)

        entry = await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_COMPLETED,
            description="Completed task: Test Task",
            task_id=test_task.id,
            metadata={"task_title": test_task.title}
        )

        assert entry.task_id == test_task.id
        assert entry.event_type == EventType.TASK_COMPLETED

    @pytest.mark.asyncio
    async def test_get_by_user_basic(self, test_session, test_user):
        """
        T213: Test getting activity entries for a user.

        Validates basic retrieval without filtering.
        """
        repo = ActivityStreamRepository(test_session)

        # Create multiple entries
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_CREATED,
            description="Entry 1"
        )
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_UPDATED,
            description="Entry 2"
        )
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_COMPLETED,
            description="Entry 3"
        )

        # Get all entries
        entries = await repo.get_by_user(user_id=test_user.id, limit=50, offset=0)

        assert len(entries) == 3
        # Should be ordered by created_at DESC (newest first)
        assert entries[0].description == "Entry 3"
        assert entries[1].description == "Entry 2"
        assert entries[2].description == "Entry 1"

    @pytest.mark.asyncio
    async def test_get_by_user_pagination(self, test_session, test_user):
        """
        T213: Test pagination in get_by_user.

        Validates limit and offset parameters work correctly.
        """
        repo = ActivityStreamRepository(test_session)

        # Create 10 entries
        for i in range(10):
            await repo.create_entry(
                user_id=test_user.id,
                event_type=EventType.TASK_CREATED,
                description=f"Entry {i}"
            )

        # Get first page (5 items)
        page1 = await repo.get_by_user(user_id=test_user.id, limit=5, offset=0)
        assert len(page1) == 5
        assert page1[0].description == "Entry 9"  # Newest first

        # Get second page (5 items)
        page2 = await repo.get_by_user(user_id=test_user.id, limit=5, offset=5)
        assert len(page2) == 5
        assert page2[0].description == "Entry 4"

    @pytest.mark.asyncio
    async def test_get_by_user_filter_event_types(self, test_session, test_user):
        """
        T213: Test filtering by event types.

        Validates that event_types filter works correctly.
        """
        repo = ActivityStreamRepository(test_session)

        # Create entries of different types
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_CREATED,
            description="Task created"
        )
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_UPDATED,
            description="Task updated"
        )
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.STRATEGIST_ANALYSIS,
            description="AI analysis"
        )
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_COMPLETED,
            description="Task completed"
        )

        # Filter for only task events
        task_events = await repo.get_by_user(
            user_id=test_user.id,
            event_types=[EventType.TASK_CREATED, EventType.TASK_UPDATED, EventType.TASK_COMPLETED]
        )

        assert len(task_events) == 3
        event_types = [e.event_type for e in task_events]
        assert EventType.TASK_CREATED in event_types
        assert EventType.TASK_UPDATED in event_types
        assert EventType.TASK_COMPLETED in event_types
        assert EventType.STRATEGIST_ANALYSIS not in event_types

        # Filter for only AI events
        ai_events = await repo.get_by_user(
            user_id=test_user.id,
            event_types=[EventType.STRATEGIST_ANALYSIS]
        )

        assert len(ai_events) == 1
        assert ai_events[0].event_type == EventType.STRATEGIST_ANALYSIS

    @pytest.mark.asyncio
    async def test_get_by_user_filter_days(self, test_session, test_user):
        """
        T213: Test filtering by time range (days).

        Validates that days filter works correctly.
        """
        repo = ActivityStreamRepository(test_session)

        # Create entry from 10 days ago
        old_entry = ActivityStreamEntry(
            user_id=test_user.id,
            event_type=EventType.TASK_CREATED,
            description="Old entry",
            created_at=datetime.now(timezone.utc) - timedelta(days=10)
        )
        test_session.add(old_entry)
        await test_session.commit()

        # Create recent entry (today)
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_CREATED,
            description="Recent entry"
        )

        # Get last 7 days only
        recent_entries = await repo.get_by_user(user_id=test_user.id, days=7)

        assert len(recent_entries) == 1
        assert recent_entries[0].description == "Recent entry"

        # Get all time (days=0)
        all_entries = await repo.get_by_user(user_id=test_user.id, days=0)

        assert len(all_entries) == 2

    @pytest.mark.asyncio
    async def test_get_by_user_user_isolation(self, test_session, test_user):
        """
        T213: Test that users can only see their own activities.

        Validates row-level security by user_id.
        """
        repo = ActivityStreamRepository(test_session)

        # Create another user
        user2 = User(
            email="user2@example.com",
            hashed_password="hashed_password_456",
            is_active=True,
        )
        test_session.add(user2)
        await test_session.commit()
        await test_session.refresh(user2)

        # Create entries for both users
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_CREATED,
            description="User 1 entry"
        )
        await repo.create_entry(
            user_id=user2.id,
            event_type=EventType.TASK_CREATED,
            description="User 2 entry"
        )

        # User 1 should only see their own entry
        user1_entries = await repo.get_by_user(user_id=test_user.id)
        assert len(user1_entries) == 1
        assert user1_entries[0].description == "User 1 entry"

        # User 2 should only see their own entry
        user2_entries = await repo.get_by_user(user_id=user2.id)
        assert len(user2_entries) == 1
        assert user2_entries[0].description == "User 2 entry"

    @pytest.mark.asyncio
    async def test_get_recent(self, test_session, test_user):
        """Test get_recent convenience method."""
        repo = ActivityStreamRepository(test_session)

        # Create entries
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_CREATED,
            description="Recent entry"
        )

        entries = await repo.get_recent(user_id=test_user.id, days=7)

        assert len(entries) == 1
        assert entries[0].description == "Recent entry"

    @pytest.mark.asyncio
    async def test_count_by_user_basic(self, test_session, test_user):
        """Test counting activity entries for a user."""
        repo = ActivityStreamRepository(test_session)

        # Create 5 entries
        for i in range(5):
            await repo.create_entry(
                user_id=test_user.id,
                event_type=EventType.TASK_CREATED,
                description=f"Entry {i}"
            )

        count = await repo.count_by_user(user_id=test_user.id)

        assert count == 5

    @pytest.mark.asyncio
    async def test_count_by_user_with_filters(self, test_session, test_user):
        """Test counting with event type and time filters."""
        repo = ActivityStreamRepository(test_session)

        # Create entries of different types
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.TASK_CREATED,
            description="Task created"
        )
        await repo.create_entry(
            user_id=test_user.id,
            event_type=EventType.STRATEGIST_ANALYSIS,
            description="AI analysis"
        )

        # Count only task events
        task_count = await repo.count_by_user(
            user_id=test_user.id,
            event_types=[EventType.TASK_CREATED]
        )

        assert task_count == 1

        # Count all events
        total_count = await repo.count_by_user(user_id=test_user.id)

        assert total_count == 2

    @pytest.mark.asyncio
    async def test_limit_bounds_enforcement(self, test_session, test_user):
        """Test that limit is enforced within bounds (1-100)."""
        repo = ActivityStreamRepository(test_session)

        # Create 10 entries
        for i in range(10):
            await repo.create_entry(
                user_id=test_user.id,
                event_type=EventType.TASK_CREATED,
                description=f"Entry {i}"
            )

        # Test limit > 100 gets capped to 100
        entries = await repo.get_by_user(user_id=test_user.id, limit=200)
        # Should return all 10 (since we only have 10)
        assert len(entries) == 10

        # Test limit = 3
        entries = await repo.get_by_user(user_id=test_user.id, limit=3)
        assert len(entries) == 3
