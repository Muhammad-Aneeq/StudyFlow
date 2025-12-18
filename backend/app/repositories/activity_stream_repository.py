"""
Activity Stream Repository for database operations.

Encapsulates all activity stream entry database queries with proper authorization checks.
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity_stream_entry import ActivityStreamEntry, EventType


class ActivityStreamRepository:
    """
    Repository for ActivityStreamEntry database operations.

    All methods enforce row-level security by verifying user_id ownership.
    Activity logging should be fail-safe - errors should not break main operations.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize activity stream repository with database session.

        Args:
            session: Async database session
        """
        self.session = session

    async def create_entry(
        self,
        user_id: UUID,
        event_type: EventType,
        description: str,
        task_id: Optional[UUID] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ActivityStreamEntry:
        """
        Create a new activity stream entry.

        Logs an event to the activity stream with associated metadata.
        This method should be called in try/except blocks to prevent
        activity logging failures from breaking main operations.

        Args:
            user_id: ID of the user this activity belongs to
            event_type: Type of event (EventType enum)
            description: Human-readable event description
            task_id: Optional task ID if event relates to a task
            metadata: Optional event-specific context data

        Returns:
            Created ActivityStreamEntry object

        Example:
            ```python
            await activity_repo.create_entry(
                user_id=current_user.id,
                event_type=EventType.TASK_CREATED,
                description=f"Created task: {task.title}",
                task_id=task.id,
                metadata={
                    "task_title": task.title,
                    "priority": task.priority,
                    "due_date": task.due_date.isoformat() if task.due_date else None
                }
            )
            ```
        """
        entry = ActivityStreamEntry(
            user_id=user_id,
            task_id=task_id,
            event_type=event_type,
            description=description,
            metadata=metadata or {},
        )

        self.session.add(entry)
        await self.session.commit()
        await self.session.refresh(entry)

        return entry

    async def get_by_user(
        self,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
        event_types: Optional[List[EventType]] = None,
        days: int = 7,
    ) -> List[ActivityStreamEntry]:
        """
        Get activity entries for a user with filtering and pagination.

        Retrieves activity stream entries ordered by created_at DESC (newest first).
        Supports filtering by event types and time range.

        Args:
            user_id: User ID to get activities for
            limit: Maximum number of entries to return (default 50, max 100)
            offset: Number of entries to skip for pagination (default 0)
            event_types: Optional list of event types to filter by
            days: Number of days to look back (default 7, 0 = all time)

        Returns:
            List of ActivityStreamEntry objects ordered by created_at DESC

        Example:
            ```python
            # Get last 7 days of task events
            entries = await activity_repo.get_by_user(
                user_id=user_id,
                limit=50,
                offset=0,
                event_types=[EventType.TASK_CREATED, EventType.TASK_COMPLETED],
                days=7
            )
            ```
        """
        # Enforce limit bounds
        limit = min(limit, 100)
        limit = max(limit, 1)
        offset = max(offset, 0)

        # Base query with user_id filter
        statement = select(ActivityStreamEntry).where(
            ActivityStreamEntry.user_id == user_id
        )

        # Filter by event types if provided
        if event_types:
            statement = statement.where(ActivityStreamEntry.event_type.in_(event_types))

        # Filter by time range if days > 0
        if days > 0:
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
            statement = statement.where(ActivityStreamEntry.created_at >= cutoff_date)

        # Order by created_at DESC (newest first)
        statement = statement.order_by(ActivityStreamEntry.created_at.desc())

        # Apply pagination
        statement = statement.offset(offset).limit(limit)

        # Execute query
        result = await self.session.execute(statement)
        entries = list(result.scalars().all())

        return entries

    async def get_recent(
        self,
        user_id: UUID,
        days: int = 7
    ) -> List[ActivityStreamEntry]:
        """
        Get recent activity entries for a user.

        Convenience method to get all activity from the last N days.

        Args:
            user_id: User ID to get activities for
            days: Number of days to look back (default 7)

        Returns:
            List of ActivityStreamEntry objects from last N days, ordered by created_at DESC
        """
        return await self.get_by_user(
            user_id=user_id,
            limit=100,
            offset=0,
            event_types=None,
            days=days
        )

    async def count_by_user(
        self,
        user_id: UUID,
        event_types: Optional[List[EventType]] = None,
        days: int = 7,
    ) -> int:
        """
        Count activity entries for a user with optional filtering.

        Used for pagination to calculate total pages.

        Args:
            user_id: User ID to count activities for
            event_types: Optional list of event types to filter by
            days: Number of days to look back (default 7, 0 = all time)

        Returns:
            Total count of matching activity entries
        """
        # Base query with user_id filter
        statement = select(func.count()).select_from(ActivityStreamEntry).where(
            ActivityStreamEntry.user_id == user_id
        )

        # Filter by event types if provided
        if event_types:
            statement = statement.where(ActivityStreamEntry.event_type.in_(event_types))

        # Filter by time range if days > 0
        if days > 0:
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
            statement = statement.where(ActivityStreamEntry.created_at >= cutoff_date)

        # Execute count query
        result = await self.session.execute(statement)
        total = result.scalar_one()

        return total
