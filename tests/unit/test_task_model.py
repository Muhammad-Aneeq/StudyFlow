"""Unit tests for Task dataclass."""

from datetime import date, datetime, timedelta

import pytest

from src.models.task import Task


class TestTaskCreation:
    """Test Task creation and initialization."""

    def test_task_creation_with_all_required_fields(self) -> None:
        """Test creating a task with all required fields."""
        task = Task(
            id=1,
            name="CS 101 Final Project",
            course="Computer Science",
            due_date=date.today() + timedelta(days=7),
            description="Build a web application",
            importance="High"
        )

        assert task.id == 1
        assert task.name == "CS 101 Final Project"
        assert task.course == "Computer Science"
        assert task.due_date == date.today() + timedelta(days=7)
        assert task.description == "Build a web application"
        assert task.importance == "High"
        assert task.priority_score == 0.0
        assert task.priority_category == "Low"
        assert task.completed is False
        assert isinstance(task.created_at, datetime)
        assert isinstance(task.updated_at, datetime)

    def test_task_creation_timestamp_auto_populated(self) -> None:
        """Test that creation_timestamp is auto-populated with datetime.now()."""
        before = datetime.now()
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="Test description",
            importance="Medium"
        )
        after = datetime.now()

        assert before <= task.created_at <= after
        assert before <= task.updated_at <= after

    def test_task_updated_at_initially_equals_created_at(self) -> None:
        """Test that updated_at is initially set to the same value as created_at."""
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="Test description",
            importance="Low"
        )

        # Allow small time difference due to execution time
        time_diff = abs((task.updated_at - task.created_at).total_seconds())
        assert time_diff < 1.0  # Less than 1 second difference


class TestTaskValidation:
    """Test Task validation logic in __post_init__."""

    def test_task_rejects_empty_name(self) -> None:
        """Test that task creation fails with empty name."""
        with pytest.raises(ValueError, match="Task name cannot be empty"):
            Task(
                id=1,
                name="",
                course="Test Course",
                due_date=date.today() + timedelta(days=1),
                description="Test",
                importance="Medium"
            )

    def test_task_rejects_whitespace_only_name(self) -> None:
        """Test that task creation fails with whitespace-only name."""
        with pytest.raises(ValueError, match="Task name cannot be empty"):
            Task(
                id=1,
                name="   ",
                course="Test Course",
                due_date=date.today() + timedelta(days=1),
                description="Test",
                importance="Medium"
            )

    def test_task_rejects_empty_course(self) -> None:
        """Test that task creation fails with empty course."""
        with pytest.raises(ValueError, match="Course name cannot be empty"):
            Task(
                id=1,
                name="Test Task",
                course="",
                due_date=date.today() + timedelta(days=1),
                description="Test",
                importance="Medium"
            )

    def test_task_rejects_whitespace_only_course(self) -> None:
        """Test that task creation fails with whitespace-only course."""
        with pytest.raises(ValueError, match="Course name cannot be empty"):
            Task(
                id=1,
                name="Test Task",
                course="   ",
                due_date=date.today() + timedelta(days=1),
                description="Test",
                importance="Medium"
            )

    def test_task_rejects_past_due_date(self) -> None:
        """Test that task creation fails with past due date."""
        with pytest.raises(ValueError, match="Due date must be in the future"):
            Task(
                id=1,
                name="Test Task",
                course="Test Course",
                due_date=date.today() - timedelta(days=1),
                description="Test",
                importance="Medium"
            )

    def test_task_accepts_today_as_due_date(self) -> None:
        """Test that task creation succeeds with today as due date."""
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today(),
            description="Test",
            importance="Medium"
        )
        assert task.due_date == date.today()

    def test_task_rejects_invalid_importance(self) -> None:
        """Test that task creation fails with invalid importance level."""
        with pytest.raises(ValueError, match="Importance must be"):
            Task(
                id=1,
                name="Test Task",
                course="Test Course",
                due_date=date.today() + timedelta(days=1),
                description="Test",
                importance="Critical"  # Invalid value
            )

    def test_task_accepts_valid_importance_levels(self) -> None:
        """Test that task creation succeeds with all valid importance levels."""
        for importance in ["Low", "Medium", "High"]:
            task = Task(
                id=1,
                name="Test Task",
                course="Test Course",
                due_date=date.today() + timedelta(days=1),
                description="Test",
                importance=importance
            )
            assert task.importance == importance

    def test_task_rejects_priority_score_below_zero(self) -> None:
        """Test that task creation fails with priority_score < 0."""
        with pytest.raises(ValueError, match="Priority score must be between 0 and 100"):
            Task(
                id=1,
                name="Test Task",
                course="Test Course",
                due_date=date.today() + timedelta(days=1),
                description="Test",
                importance="Medium",
                priority_score=-5.0
            )

    def test_task_rejects_priority_score_above_100(self) -> None:
        """Test that task creation fails with priority_score > 100."""
        with pytest.raises(ValueError, match="Priority score must be between 0 and 100"):
            Task(
                id=1,
                name="Test Task",
                course="Test Course",
                due_date=date.today() + timedelta(days=1),
                description="Test",
                importance="Medium",
                priority_score=105.0
            )

    def test_task_accepts_empty_description(self) -> None:
        """Test that task creation succeeds with empty description."""
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="",
            importance="Medium"
        )
        assert task.description == ""


class TestTaskAttributes:
    """Test Task attribute access and defaults."""

    def test_task_default_priority_score(self) -> None:
        """Test that priority_score defaults to 0.0."""
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="Test",
            importance="Medium"
        )
        assert task.priority_score == 0.0

    def test_task_default_priority_category(self) -> None:
        """Test that priority_category defaults to 'Low'."""
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="Test",
            importance="Medium"
        )
        assert task.priority_category == "Low"

    def test_task_default_completed(self) -> None:
        """Test that completed defaults to False."""
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="Test",
            importance="Medium"
        )
        assert task.completed is False

    def test_task_can_set_custom_priority_values(self) -> None:
        """Test that priority_score and priority_category can be set."""
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="Test",
            importance="High",
            priority_score=85.5,
            priority_category="Urgent"
        )
        assert task.priority_score == 85.5
        assert task.priority_category == "Urgent"
