"""Unit tests for FileStorage class."""

import json
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from src.models.task import Task
from src.services.file_storage import FileStorage


@pytest.fixture
def temp_storage_file(tmp_path: Path) -> Path:
    """Create a temporary storage file path."""
    return tmp_path / "test_tasks.json"


@pytest.fixture
def sample_task() -> Task:
    """Create a sample task for testing."""
    return Task(
        id=1,
        name="CS 101 Final Project",
        course="Computer Science",
        due_date=date.today() + timedelta(days=7),
        description="Build a web application",
        importance="High",
        priority_score=85.5,
        priority_category="Urgent",
        completed=False
    )


@pytest.fixture
def sample_tasks() -> list[Task]:
    """Create a list of sample tasks for testing."""
    return [
        Task(
            id=1,
            name="CS 101 Final Project",
            course="Computer Science",
            due_date=date.today() + timedelta(days=7),
            description="Build a web application",
            importance="High",
            priority_score=85.5,
            priority_category="Urgent",
            completed=False
        ),
        Task(
            id=2,
            name="Math Homework",
            course="Calculus",
            due_date=date.today() + timedelta(days=2),
            description="Chapter 5 problems",
            importance="Medium",
            priority_score=62.0,
            priority_category="High",
            completed=True
        )
    ]


class TestFileStorageInitialization:
    """Test FileStorage initialization."""

    def test_file_storage_creation_with_default_path(self) -> None:
        """Test creating FileStorage with default path."""
        storage = FileStorage()
        assert storage.file_path is not None
        assert str(storage.file_path).endswith("tasks.json")

    def test_file_storage_creation_with_custom_path(self, temp_storage_file: Path) -> None:
        """Test creating FileStorage with custom path."""
        storage = FileStorage(file_path=temp_storage_file)
        assert storage.file_path == temp_storage_file


class TestSaveToFile:
    """Test save_to_file functionality."""

    def test_save_single_task_to_file(
        self, temp_storage_file: Path, sample_task: Task
    ) -> None:
        """Test saving a single task to file."""
        storage = FileStorage(file_path=temp_storage_file)
        storage.save_to_file([sample_task])

        assert temp_storage_file.exists()

        # Verify file contains valid JSON
        with open(temp_storage_file) as f:
            data = json.load(f)
            assert len(data) == 1
            assert data[0]["name"] == "CS 101 Final Project"
            assert data[0]["id"] == 1

    def test_save_multiple_tasks_to_file(
        self, temp_storage_file: Path, sample_tasks: list[Task]
    ) -> None:
        """Test saving multiple tasks to file."""
        storage = FileStorage(file_path=temp_storage_file)
        storage.save_to_file(sample_tasks)

        assert temp_storage_file.exists()

        with open(temp_storage_file) as f:
            data = json.load(f)
            assert len(data) == 2
            assert data[0]["name"] == "CS 101 Final Project"
            assert data[1]["name"] == "Math Homework"

    def test_save_empty_task_list(self, temp_storage_file: Path) -> None:
        """Test saving an empty task list."""
        storage = FileStorage(file_path=temp_storage_file)
        storage.save_to_file([])

        assert temp_storage_file.exists()

        with open(temp_storage_file) as f:
            data = json.load(f)
            assert len(data) == 0
            assert data == []

    def test_save_overwrites_existing_file(
        self, temp_storage_file: Path, sample_task: Task
    ) -> None:
        """Test that save_to_file overwrites existing file."""
        storage = FileStorage(file_path=temp_storage_file)

        # Save first task
        storage.save_to_file([sample_task])

        # Save a different task (should overwrite)
        new_task = Task(
            id=99,
            name="New Task",
            course="New Course",
            due_date=date.today() + timedelta(days=1),
            description="New description",
            importance="Low"
        )
        storage.save_to_file([new_task])

        with open(temp_storage_file) as f:
            data = json.load(f)
            assert len(data) == 1
            assert data[0]["id"] == 99
            assert data[0]["name"] == "New Task"


class TestLoadFromFile:
    """Test load_from_file functionality."""

    def test_load_tasks_from_file(
        self, temp_storage_file: Path, sample_tasks: list[Task]
    ) -> None:
        """Test loading tasks from file."""
        storage = FileStorage(file_path=temp_storage_file)
        storage.save_to_file(sample_tasks)

        # Load tasks back
        loaded_tasks = storage.load_from_file()

        assert len(loaded_tasks) == 2
        assert loaded_tasks[0].name == "CS 101 Final Project"
        assert loaded_tasks[0].id == 1
        assert loaded_tasks[1].name == "Math Homework"
        assert loaded_tasks[1].id == 2

    def test_load_from_nonexistent_file(self, temp_storage_file: Path) -> None:
        """Test loading from a file that doesn't exist."""
        storage = FileStorage(file_path=temp_storage_file)
        loaded_tasks = storage.load_from_file()

        # Should return empty list when file doesn't exist
        assert loaded_tasks == []

    def test_load_from_empty_file(self, temp_storage_file: Path) -> None:
        """Test loading from an empty file."""
        storage = FileStorage(file_path=temp_storage_file)
        storage.save_to_file([])

        loaded_tasks = storage.load_from_file()
        assert loaded_tasks == []

    def test_load_handles_corrupted_json(self, temp_storage_file: Path) -> None:
        """Test loading from a file with corrupted JSON."""
        # Write corrupted JSON to file
        with open(temp_storage_file, "w") as f:
            f.write("{invalid json content")

        storage = FileStorage(file_path=temp_storage_file)
        loaded_tasks = storage.load_from_file()

        # Should return empty list and handle error gracefully
        assert loaded_tasks == []


class TestDataIntegrity:
    """Test data integrity after save/load cycle."""

    def test_task_attributes_preserved_after_save_load(
        self, temp_storage_file: Path, sample_task: Task
    ) -> None:
        """Test that all task attributes are preserved after save/load cycle."""
        storage = FileStorage(file_path=temp_storage_file)
        storage.save_to_file([sample_task])

        loaded_tasks = storage.load_from_file()
        loaded_task = loaded_tasks[0]

        assert loaded_task.id == sample_task.id
        assert loaded_task.name == sample_task.name
        assert loaded_task.course == sample_task.course
        assert loaded_task.due_date == sample_task.due_date
        assert loaded_task.description == sample_task.description
        assert loaded_task.importance == sample_task.importance
        assert loaded_task.priority_score == sample_task.priority_score
        assert loaded_task.priority_category == sample_task.priority_category
        assert loaded_task.completed == sample_task.completed

    def test_datetime_serialization(
        self, temp_storage_file: Path, sample_task: Task
    ) -> None:
        """Test that datetime fields are properly serialized/deserialized."""
        storage = FileStorage(file_path=temp_storage_file)
        storage.save_to_file([sample_task])

        loaded_tasks = storage.load_from_file()
        loaded_task = loaded_tasks[0]

        # Datetime objects should be preserved (or at least their values)
        assert isinstance(loaded_task.created_at, datetime)
        assert isinstance(loaded_task.updated_at, datetime)

    def test_date_serialization(
        self, temp_storage_file: Path, sample_task: Task
    ) -> None:
        """Test that date fields are properly serialized/deserialized."""
        storage = FileStorage(file_path=temp_storage_file)
        storage.save_to_file([sample_task])

        loaded_tasks = storage.load_from_file()
        loaded_task = loaded_tasks[0]

        # Date objects should be preserved
        assert isinstance(loaded_task.due_date, date)
        assert loaded_task.due_date == sample_task.due_date
