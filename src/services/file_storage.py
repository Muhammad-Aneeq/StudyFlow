"""File storage service for persisting tasks to JSON."""

import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

from src.models.task import Task


class FileStorage:
    """
    Handles saving and loading tasks to/from JSON file.

    Provides persistent storage for tasks with automatic serialization
    and deserialization of Task objects.
    """

    def __init__(self, file_path: Path | None = None) -> None:
        """
        Initialize FileStorage with a file path.

        Args:
            file_path: Path to the storage file. If None, uses default location
                      in the current directory (tasks.json).
        """
        if file_path is None:
            self.file_path = Path("tasks.json")
        else:
            self.file_path = file_path

    def save_to_file(self, tasks: list[Task]) -> None:
        """
        Save tasks to JSON file.

        Serializes all Task objects to JSON format and writes to file.
        Overwrites existing file content.

        Args:
            tasks: List of Task objects to save
        """
        # Convert tasks to dictionaries for JSON serialization
        tasks_data = []
        for task in tasks:
            task_dict: dict[str, Any] = {
                "id": task.id,
                "name": task.name,
                "course": task.course,
                "due_date": task.due_date.isoformat(),  # ISO format: YYYY-MM-DD
                "description": task.description,
                "importance": task.importance,
                "priority_score": task.priority_score,
                "priority_category": task.priority_category,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),  # ISO format with time
                "updated_at": task.updated_at.isoformat(),
            }
            tasks_data.append(task_dict)

        # Write to file
        with open(self.file_path, "w") as f:
            json.dump(tasks_data, f, indent=2)

    def load_from_file(self) -> list[Task]:
        """
        Load tasks from JSON file.

        Deserializes JSON data and creates Task objects.
        Returns empty list if file doesn't exist or is corrupted.

        Returns:
            List of Task objects loaded from file
        """
        # Handle file not found
        if not self.file_path.exists():
            return []

        try:
            with open(self.file_path) as f:
                tasks_data = json.load(f)

            # Convert dictionaries back to Task objects
            tasks = []
            for task_dict in tasks_data:
                task = Task(
                    id=task_dict["id"],
                    name=task_dict["name"],
                    course=task_dict["course"],
                    due_date=date.fromisoformat(task_dict["due_date"]),
                    description=task_dict["description"],
                    importance=task_dict["importance"],
                    priority_score=task_dict["priority_score"],
                    priority_category=task_dict["priority_category"],
                    completed=task_dict["completed"],
                    created_at=datetime.fromisoformat(task_dict["created_at"]),
                    updated_at=datetime.fromisoformat(task_dict["updated_at"]),
                )
                tasks.append(task)

            return tasks

        except (json.JSONDecodeError, KeyError, ValueError):
            # Handle corrupted JSON or missing fields gracefully
            # In production, we might want to log this error
            return []
