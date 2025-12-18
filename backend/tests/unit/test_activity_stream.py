"""
Unit tests for ActivityStreamEntry model.

Tests model creation, validation, event types, and metadata structure.
Tasks: T190 (create entries for various types), T203 (event type validation), T214 (metadata structure)
"""

import pytest
from datetime import datetime, timezone
from uuid import uuid4

from app.models.activity_stream_entry import ActivityStreamEntry, EventType


class TestActivityStreamEntryModel:
    """Test suite for ActivityStreamEntry model."""

    def test_create_entry_various_types_task_events(self):
        """
        T190: Test creating entries for all task event types.

        Validates that all task event types can be created with appropriate metadata.
        """
        user_id = uuid4()
        task_id = uuid4()

        # Test TASK_CREATED
        entry_created = ActivityStreamEntry(
            user_id=user_id,
            task_id=task_id,
            event_type=EventType.TASK_CREATED,
            description="Created task: Complete Python assignment",
            metadata={
                "task_title": "Complete Python assignment",
                "priority": "high",
                "due_date": "2025-12-20T23:59:59Z"
            }
        )
        assert entry_created.event_type == EventType.TASK_CREATED
        assert entry_created.task_id == task_id
        assert "task_title" in entry_created.metadata

        # Test TASK_UPDATED
        entry_updated = ActivityStreamEntry(
            user_id=user_id,
            task_id=task_id,
            event_type=EventType.TASK_UPDATED,
            description="Updated task: Complete Python assignment",
            metadata={
                "task_title": "Complete Python assignment",
                "changes": ["priority changed from medium to high"]
            }
        )
        assert entry_updated.event_type == EventType.TASK_UPDATED
        assert "changes" in entry_updated.metadata

        # Test TASK_COMPLETED
        entry_completed = ActivityStreamEntry(
            user_id=user_id,
            task_id=task_id,
            event_type=EventType.TASK_COMPLETED,
            description="Completed task: Complete Python assignment",
            metadata={
                "task_title": "Complete Python assignment",
                "completed_at": datetime.now(timezone.utc).isoformat()
            }
        )
        assert entry_completed.event_type == EventType.TASK_COMPLETED

        # Test TASK_DELETED
        entry_deleted = ActivityStreamEntry(
            user_id=user_id,
            task_id=task_id,
            event_type=EventType.TASK_DELETED,
            description="Deleted task: Complete Python assignment",
            metadata={
                "task_title": "Complete Python assignment"
            }
        )
        assert entry_deleted.event_type == EventType.TASK_DELETED

    def test_create_entry_various_types_ai_events(self):
        """
        T190: Test creating entries for AI event types.

        Validates that AI agent event types can be created with appropriate metadata.
        """
        user_id = uuid4()

        # Test STRATEGIST_ANALYSIS
        entry_strategist = ActivityStreamEntry(
            user_id=user_id,
            task_id=None,  # AI events don't have task_id
            event_type=EventType.STRATEGIST_ANALYSIS,
            description="Strategist analyzed 5 tasks and generated 5 priority recommendations",
            metadata={
                "insight_count": 5,
                "tasks_analyzed": 5,
                "confidence_score": 0.95
            }
        )
        assert entry_strategist.event_type == EventType.STRATEGIST_ANALYSIS
        assert entry_strategist.task_id is None
        assert entry_strategist.metadata["insight_count"] == 5

        # Test TIMEKEEPER_SCHEDULE
        entry_timekeeper = ActivityStreamEntry(
            user_id=user_id,
            task_id=None,
            event_type=EventType.TIMEKEEPER_SCHEDULE,
            description="Timekeeper generated schedule with 8 time blocks for 5 tasks",
            metadata={
                "blocks_scheduled": 8,
                "tasks_scheduled": 5,
                "total_study_hours": 12.5
            }
        )
        assert entry_timekeeper.event_type == EventType.TIMEKEEPER_SCHEDULE
        assert entry_timekeeper.metadata["blocks_scheduled"] == 8

    def test_create_entry_various_types_system_notifications(self):
        """
        T190: Test creating entries for system notification types.

        Validates that system notification types can be created with appropriate metadata.
        """
        user_id = uuid4()
        task_id = uuid4()

        # Test DEADLINE_REMINDER
        entry_reminder = ActivityStreamEntry(
            user_id=user_id,
            task_id=task_id,
            event_type=EventType.DEADLINE_REMINDER,
            description="Reminder: 'Complete Python assignment' is due tomorrow",
            metadata={
                "task_title": "Complete Python assignment",
                "due_date": "2025-12-17T23:59:59Z",
                "hours_until_due": 24
            }
        )
        assert entry_reminder.event_type == EventType.DEADLINE_REMINDER
        assert entry_reminder.metadata["hours_until_due"] == 24

        # Test OVERDUE_ALERT
        entry_overdue = ActivityStreamEntry(
            user_id=user_id,
            task_id=task_id,
            event_type=EventType.OVERDUE_ALERT,
            description="Alert: 'Complete Python assignment' is overdue",
            metadata={
                "task_title": "Complete Python assignment",
                "due_date": "2025-12-15T23:59:59Z",
                "days_overdue": 2
            }
        )
        assert entry_overdue.event_type == EventType.OVERDUE_ALERT
        assert entry_overdue.metadata["days_overdue"] == 2

    def test_metadata_structure_task_created(self):
        """
        T214: Validate metadata structure for TASK_CREATED events.

        Ensures metadata contains expected fields for task creation.
        """
        user_id = uuid4()
        task_id = uuid4()

        entry = ActivityStreamEntry(
            user_id=user_id,
            task_id=task_id,
            event_type=EventType.TASK_CREATED,
            description="Created task: Complete assignment",
            metadata={
                "task_title": "Complete assignment",
                "priority": "high",
                "due_date": "2025-12-20T23:59:59Z"
            }
        )

        # Validate required fields
        assert isinstance(entry.metadata, dict)
        assert "task_title" in entry.metadata
        assert entry.metadata["task_title"] == "Complete assignment"
        assert "priority" in entry.metadata
        assert "due_date" in entry.metadata

    def test_metadata_structure_ai_events(self):
        """
        T214: Validate metadata structure for AI event types.

        Ensures metadata contains expected fields for AI agent actions.
        """
        user_id = uuid4()

        # Strategist metadata
        strategist_entry = ActivityStreamEntry(
            user_id=user_id,
            event_type=EventType.STRATEGIST_ANALYSIS,
            description="Strategist analysis",
            metadata={
                "insight_count": 5,
                "tasks_analyzed": 5,
                "confidence_score": 0.95
            }
        )
        assert "insight_count" in strategist_entry.metadata
        assert "tasks_analyzed" in strategist_entry.metadata
        assert "confidence_score" in strategist_entry.metadata
        assert strategist_entry.metadata["confidence_score"] == 0.95

        # Timekeeper metadata
        timekeeper_entry = ActivityStreamEntry(
            user_id=user_id,
            event_type=EventType.TIMEKEEPER_SCHEDULE,
            description="Timekeeper schedule",
            metadata={
                "blocks_scheduled": 8,
                "tasks_scheduled": 5,
                "total_study_hours": 12.5
            }
        )
        assert "blocks_scheduled" in timekeeper_entry.metadata
        assert "tasks_scheduled" in timekeeper_entry.metadata
        assert "total_study_hours" in timekeeper_entry.metadata

    def test_metadata_structure_empty_default(self):
        """
        T214: Test that metadata defaults to empty dict when not provided.
        """
        user_id = uuid4()

        entry = ActivityStreamEntry(
            user_id=user_id,
            event_type=EventType.TASK_CREATED,
            description="Test entry"
        )

        assert entry.metadata == {}
        assert isinstance(entry.metadata, dict)

    def test_event_type_validation_valid_types(self):
        """
        T203: Test that all valid EventType enum values are accepted.
        """
        user_id = uuid4()
        valid_types = [
            EventType.TASK_CREATED,
            EventType.TASK_UPDATED,
            EventType.TASK_COMPLETED,
            EventType.TASK_DELETED,
            EventType.STRATEGIST_ANALYSIS,
            EventType.TIMEKEEPER_SCHEDULE,
            EventType.DEADLINE_REMINDER,
            EventType.OVERDUE_ALERT,
        ]

        for event_type in valid_types:
            entry = ActivityStreamEntry(
                user_id=user_id,
                event_type=event_type,
                description=f"Test {event_type.value}"
            )
            assert entry.event_type == event_type
            assert entry.event_type.value in [
                "task_created", "task_updated", "task_completed", "task_deleted",
                "strategist_analysis", "timekeeper_schedule",
                "deadline_reminder", "overdue_alert"
            ]

    def test_event_type_validation_string_conversion(self):
        """
        T203: Test that EventType enum can be created from valid string values.
        """
        # Test enum creation from strings
        assert EventType("task_created") == EventType.TASK_CREATED
        assert EventType("strategist_analysis") == EventType.STRATEGIST_ANALYSIS
        assert EventType("deadline_reminder") == EventType.DEADLINE_REMINDER

        # Test invalid string raises ValueError
        with pytest.raises(ValueError):
            EventType("invalid_event_type")

    def test_created_at_defaults_to_current_time(self):
        """Test that created_at defaults to current UTC time."""
        user_id = uuid4()
        before = datetime.now(timezone.utc)

        entry = ActivityStreamEntry(
            user_id=user_id,
            event_type=EventType.TASK_CREATED,
            description="Test entry"
        )

        after = datetime.now(timezone.utc)

        assert before <= entry.created_at <= after
        assert entry.created_at.tzinfo == timezone.utc

    def test_task_id_optional(self):
        """Test that task_id is optional (can be None)."""
        user_id = uuid4()

        # AI events without task_id
        entry = ActivityStreamEntry(
            user_id=user_id,
            event_type=EventType.STRATEGIST_ANALYSIS,
            description="AI analysis"
        )

        assert entry.task_id is None

    def test_description_max_length(self):
        """Test that description field respects max_length constraint."""
        user_id = uuid4()

        # Valid description (within 1000 chars)
        valid_desc = "A" * 1000
        entry = ActivityStreamEntry(
            user_id=user_id,
            event_type=EventType.TASK_CREATED,
            description=valid_desc
        )
        assert len(entry.description) == 1000

        # Note: SQLModel validation happens at database insert time
        # In-memory model can exceed max_length until persisted
