"""Task dataclass for representing academic obligations."""

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Literal


@dataclass
class Task:
    """
    Represents an academic task or obligation.

    Attributes:
        id: Unique auto-incrementing identifier
        name: Task name (e.g., "CS 101 Final Project")
        course: Course name (e.g., "Computer Science")
        due_date: Deadline for task completion
        description: Detailed task description for complexity analysis
        importance: Student-stated importance level
        priority_score: Calculated priority score (0-100)
        priority_category: Priority category based on score
        completed: Completion status
        created_at: Timestamp when task was created
        updated_at: Timestamp of last modification
    """

    id: int
    name: str
    course: str
    due_date: date
    description: str
    importance: Literal["Low", "Medium", "High"]
    priority_score: float = 0.0
    priority_category: Literal["Low", "Medium", "High", "Urgent"] = "Low"
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        """Validate task data after initialization."""
        # Validate name
        if not self.name.strip():
            raise ValueError("Task name cannot be empty")

        # Validate course
        if not self.course.strip():
            raise ValueError("Course name cannot be empty")

        # Validate due date (must be today or in the future)
        if self.due_date < date.today():
            raise ValueError(
                f"Due date must be in the future (today or later), got {self.due_date}"
            )

        # Validate importance
        if self.importance not in ["Low", "Medium", "High"]:
            raise ValueError(
                f"Importance must be 'Low', 'Medium', or 'High', got '{self.importance}'"
            )

        # Validate priority score
        if not (0.0 <= self.priority_score <= 100.0):
            raise ValueError(
                f"Priority score must be between 0 and 100, got {self.priority_score}"
            )
