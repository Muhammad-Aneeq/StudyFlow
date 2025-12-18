"""
Activity Stream Entry model for logging platform events.

Tracks all significant user actions, AI agent operations, and system notifications
to provide a comprehensive activity history for transparency and debugging.
"""

from datetime import datetime, timezone, timedelta
from enum import Enum
from typing import TYPE_CHECKING, Dict, Any, Optional
from uuid import UUID, uuid4

from sqlalchemy import Column, Index, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.task import Task
    from app.models.user import User


class EventType(str, Enum):
    """
    Event types for activity stream entries.

    Categorizes all platform events into distinct types for filtering and display.
    """
    # Task events - user actions on tasks
    TASK_CREATED = "task_created"
    TASK_UPDATED = "task_updated"
    TASK_COMPLETED = "task_completed"
    TASK_DELETED = "task_deleted"

    # AI events - AI agent actions
    STRATEGIST_ANALYSIS = "strategist_analysis"
    TIMEKEEPER_SCHEDULE = "timekeeper_schedule"

    # System notifications - automated alerts
    DEADLINE_REMINDER = "deadline_reminder"
    OVERDUE_ALERT = "overdue_alert"


class ActivityStreamEntry(SQLModel, table=True):
    """
    Activity stream entry model for event logging.

    Records all significant platform events with metadata for comprehensive
    activity tracking and audit trails.

    Attributes:
        id: Unique entry identifier (UUID)
        user_id: Foreign key to user who owns this activity
        task_id: Optional foreign key to associated task
        event_type: Type of event (see EventType enum)
        description: Human-readable event description
        event_metadata: JSON object with event-specific context
        created_at: Event timestamp (UTC)
        user: Relationship to user
        task: Relationship to task (optional)
    """

    __tablename__ = "activity_stream_entries"

    # Primary Key
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True,
        nullable=False,
        description="Unique activity entry identifier"
    )

    # Foreign Keys
    user_id: UUID = Field(
        foreign_key="users.id",
        nullable=False,
        index=True,
        description="Foreign key to user who owns this activity"
    )

    task_id: Optional[UUID] = Field(
        default=None,
        foreign_key="tasks.id",
        nullable=True,
        index=True,
        description="Optional foreign key to associated task"
    )

    # Event Fields
    event_type: EventType = Field(
        nullable=False,
        index=True,
        description="Type of event (see EventType enum)"
    )

    description: str = Field(
        nullable=False,
        max_length=1000,
        description="Human-readable event description"
    )

    # JSONB metadata for event-specific context
    # SQLModel doesn't directly support JSONB, so we use sa_column for PostgreSQL-specific type
    event_metadata: Dict[str, Any] = Field(
        default={},
        sa_column=Column(JSONB, nullable=False, server_default='{}'),
        description="JSON object with event-specific context",
        alias="metadata"  # For backwards compatibility with API
    )

    # Timestamp (timezone-aware)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False, index=True),
        description="Event timestamp (UTC, timezone-aware)"
    )

    # Relationships
    user: "User" = Relationship()
    task: Optional["Task"] = Relationship()

    # Composite indexes for efficient querying
    __table_args__ = (
        Index('ix_activity_stream_entries_user_created', 'user_id', 'created_at'),
        Index('ix_activity_stream_entries_user_event_type', 'user_id', 'event_type'),
    )

    class Config:
        """SQLModel configuration."""
        json_schema_extra = {
            "example": {
                "event_type": "task_created",
                "description": "Created task: Complete Python assignment",
                "metadata": {
                    "task_title": "Complete Python assignment",
                    "priority": "high",
                    "due_date": "2025-12-20T23:59:59Z"
                }
            }
        }
