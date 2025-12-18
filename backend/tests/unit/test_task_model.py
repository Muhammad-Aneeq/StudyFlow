"""
Unit tests for Task model validators.

Tests model-level validation logic for tasks including field constraints and relationships.
"""

import pytest
from datetime import datetime, timezone
from uuid import uuid4

from app.models.task import Task, TaskPriority


class TestTaskModelValidators:
    """Test Task model field validators."""

    def test_task_creation_with_valid_data(self):
        """Test creating a task with valid data succeeds."""
        user_id = uuid4()
        course_id = uuid4()

        task = Task(
            user_id=user_id,
            course_id=course_id,
            title="Complete assignment",
            description="Finish the Python project",
            priority=TaskPriority.HIGH,
            estimated_minutes=120,
            importance=5,
        )

        assert task.title == "Complete assignment"
        assert task.description == "Finish the Python project"
        assert task.priority == TaskPriority.HIGH
        assert task.estimated_minutes == 120
        assert task.importance == 5
        assert task.completed is False  # Default value

    def test_task_title_validation_empty_string(self):
        """Test that empty title after stripping raises ValueError."""
        user_id = uuid4()

        with pytest.raises(ValueError, match="Task title cannot be empty"):
            Task(
                user_id=user_id,
                title="   ",  # Only whitespace
                priority=TaskPriority.MEDIUM,
            )

    def test_task_title_validation_strips_whitespace(self):
        """Test that title is stripped of leading/trailing whitespace."""
        user_id = uuid4()

        task = Task(
            user_id=user_id,
            title="  Task Title  ",
            priority=TaskPriority.MEDIUM,
        )

        assert task.title == "Task Title"

    def test_task_title_max_length_validation(self):
        """Test that title exceeding 200 characters raises ValueError."""
        user_id = uuid4()
        long_title = "A" * 201

        with pytest.raises(ValueError, match="Task title cannot exceed 200 characters"):
            Task(
                user_id=user_id,
                title=long_title,
                priority=TaskPriority.MEDIUM,
            )

    def test_task_description_validation_empty_string_returns_none(self):
        """Test that empty description after stripping returns None."""
        user_id = uuid4()

        task = Task(
            user_id=user_id,
            title="Task",
            description="   ",  # Only whitespace
            priority=TaskPriority.MEDIUM,
        )

        assert task.description is None

    def test_task_description_max_length_validation(self):
        """Test that description exceeding 2000 characters raises ValueError."""
        user_id = uuid4()
        long_description = "A" * 2001

        with pytest.raises(ValueError, match="Task description cannot exceed 2000 characters"):
            Task(
                user_id=user_id,
                title="Task",
                description=long_description,
                priority=TaskPriority.MEDIUM,
            )

    def test_task_estimated_minutes_positive_validation(self):
        """Test that estimated_minutes must be positive."""
        user_id = uuid4()

        with pytest.raises(ValueError, match="Estimated minutes must be greater than 0"):
            Task(
                user_id=user_id,
                title="Task",
                priority=TaskPriority.MEDIUM,
                estimated_minutes=0,
            )

        with pytest.raises(ValueError, match="Estimated minutes must be greater than 0"):
            Task(
                user_id=user_id,
                title="Task",
                priority=TaskPriority.MEDIUM,
                estimated_minutes=-10,
            )

    def test_task_importance_range_validation(self):
        """Test that importance must be between 1 and 5."""
        user_id = uuid4()

        # Test too low
        with pytest.raises(ValueError, match="Importance must be between 1 and 5"):
            Task(
                user_id=user_id,
                title="Task",
                priority=TaskPriority.MEDIUM,
                importance=0,
            )

        # Test too high
        with pytest.raises(ValueError, match="Importance must be between 1 and 5"):
            Task(
                user_id=user_id,
                title="Task",
                priority=TaskPriority.MEDIUM,
                importance=6,
            )

        # Test valid values
        for importance in [1, 2, 3, 4, 5]:
            task = Task(
                user_id=user_id,
                title="Task",
                priority=TaskPriority.MEDIUM,
                importance=importance,
            )
            assert task.importance == importance

    def test_task_priority_enum_validation(self):
        """Test that priority accepts valid enum values."""
        user_id = uuid4()

        # Test all valid priorities
        for priority in [TaskPriority.LOW, TaskPriority.MEDIUM, TaskPriority.HIGH]:
            task = Task(
                user_id=user_id,
                title="Task",
                priority=priority,
            )
            assert task.priority == priority

    def test_task_priority_string_conversion(self):
        """Test that priority string values are converted to enum."""
        user_id = uuid4()

        task = Task(
            user_id=user_id,
            title="Task",
            priority="HIGH",
        )

        assert task.priority == TaskPriority.HIGH

    def test_task_default_values(self):
        """Test that task default values are set correctly."""
        user_id = uuid4()

        task = Task(
            user_id=user_id,
            title="Task",
        )

        assert task.priority == TaskPriority.MEDIUM  # Default priority
        assert task.completed is False  # Default completed status
        assert task.description is None
        assert task.due_date is None
        assert task.estimated_minutes is None
        assert task.importance is None
        assert task.course_id is None

    def test_task_timestamps_are_set(self):
        """Test that created_at and updated_at are set automatically."""
        user_id = uuid4()

        task = Task(
            user_id=user_id,
            title="Task",
            priority=TaskPriority.MEDIUM,
        )

        assert task.created_at is not None
        assert task.updated_at is not None
        assert isinstance(task.created_at, datetime)
        assert isinstance(task.updated_at, datetime)
