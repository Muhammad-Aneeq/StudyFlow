"""Task manager service for CRUD operations on tasks."""

from datetime import date, datetime
from pathlib import Path
from typing import Literal, cast

from src.models.task import Task
from src.services.file_storage import FileStorage


class TaskManager:
    """
    Manages task CRUD operations with in-memory storage and file persistence.

    Maintains a list of tasks, auto-incrementing IDs, and an index for fast lookups.
    Automatically saves to file after modifications.
    """

    def __init__(self, storage_file: Path | None = None) -> None:
        """
        Initialize TaskManager with in-memory storage and file persistence.

        Args:
            storage_file: Optional path to storage file. If None, uses default (tasks.json).
        """
        # In-memory storage
        self.tasks: list[Task] = []
        self.next_task_id: int = 1
        self.task_index: dict[int, Task] = {}

        # File storage
        self.file_storage = FileStorage(file_path=storage_file)

        # Load existing tasks from file on startup
        self._load_from_file()

    def _load_from_file(self) -> None:
        """Load tasks from file storage on startup."""
        try:
            loaded_tasks = self.file_storage.load_from_file()
            if loaded_tasks:
                self.tasks = loaded_tasks
                # Rebuild index
                for task in self.tasks:
                    self.task_index[task.id] = task
                # Set next_task_id to max ID + 1
                if self.tasks:
                    max_id = max(task.id for task in self.tasks)
                    self.next_task_id = max_id + 1
        except Exception:
            # Handle load errors gracefully - start with empty task list
            self.tasks = []
            self.task_index = {}
            self.next_task_id = 1

    def _save_to_file(self) -> None:
        """Save tasks to file storage after modifications."""
        try:
            self.file_storage.save_to_file(self.tasks)
        except Exception:
            # In production, we'd want to log this error
            # For now, silently continue (app still works with in-memory data)
            pass

    def add_task(
        self,
        name: str,
        course: str,
        due_date: "date",
        description: str,
        importance: str,
    ) -> Task:
        """
        Add a new task to the manager.

        Args:
            name: Task name
            course: Course name
            due_date: Due date for the task
            description: Task description
            importance: Importance level ("Low", "Medium", "High")

        Returns:
            The newly created Task object
        """
        # Create new task with auto-increment ID
        # Cast importance to Literal type after validation happens in Task.__post_init__
        task = Task(
            id=self.next_task_id,
            name=name,
            course=course,
            due_date=due_date,
            description=description,
            importance=cast("Literal['Low', 'Medium', 'High']", importance),
        )

        # Add to storage structures
        self.tasks.append(task)
        self.task_index[task.id] = task

        # Increment ID counter
        self.next_task_id += 1

        # Auto-save to file
        self._save_to_file()

        return task

    def get_task_by_id(self, task_id: int) -> Task | None:
        """
        Get a task by its ID.

        Args:
            task_id: The ID of the task to retrieve

        Returns:
            The Task object if found, None otherwise
        """
        return self.task_index.get(task_id)

    def get_all_tasks(self) -> list[Task]:
        """
        Get all tasks.

        Returns:
            List of all tasks
        """
        return self.tasks.copy()

    def update_task(
        self,
        task_id: int,
        name: str | None = None,
        course: str | None = None,
        due_date: date | None = None,
        description: str | None = None,
        importance: str | None = None,
    ) -> Task | None:
        """
        Update a task's fields.

        Args:
            task_id: The ID of the task to update
            name: New task name (if provided)
            course: New course name (if provided)
            due_date: New due date (if provided)
            description: New description (if provided)
            importance: New importance level (if provided)

        Returns:
            The updated Task object if found, None otherwise
        """
        task = self.get_task_by_id(task_id)
        if task is None:
            return None

        # Update fields if provided
        if name is not None:
            task.name = name
        if course is not None:
            task.course = course
        if due_date is not None:
            task.due_date = due_date
        if description is not None:
            task.description = description
        if importance is not None:
            # Cast after validation happens in __post_init__
            task.importance = cast("Literal['Low', 'Medium', 'High']", importance)

        # Update timestamp
        task.updated_at = datetime.now()

        # Validate updated task
        task.__post_init__()

        # Auto-save to file
        self._save_to_file()

        return task

    def mark_task_complete(self, task_id: int) -> Task | None:
        """
        Mark a task as completed.

        Args:
            task_id: The ID of the task to complete

        Returns:
            The updated Task object if found, None otherwise
        """
        task = self.get_task_by_id(task_id)
        if task is None:
            return None

        task.completed = True
        task.updated_at = datetime.now()

        # Auto-save to file
        self._save_to_file()

        return task

    def delete_task(self, task_id: int) -> bool:
        """
        Delete a task by ID.

        Note: The deleted ID is never reused (IDs auto-increment).

        Args:
            task_id: The ID of the task to delete

        Returns:
            True if task was deleted, False if task not found
        """
        task = self.get_task_by_id(task_id)
        if task is None:
            return False

        # Remove from storage structures
        self.tasks.remove(task)
        del self.task_index[task_id]

        # Auto-save to file
        self._save_to_file()

        return True

    def sort_tasks_by_priority(self) -> list[Task]:
        """
        Get all tasks sorted by priority score (descending).

        Returns:
            List of tasks sorted by priority (highest first)
        """
        return sorted(self.tasks, key=lambda t: t.priority_score, reverse=True)
