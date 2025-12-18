"""
Task model for managing student assignments and todos.

Represents a task/assignment with priority, due date, course association, and completion tracking.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4

from pydantic import field_validator
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.course import Course
    from app.models.user import User


class TaskPriority(str, Enum):
    """Task priority levels for urgency classification."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Task(SQLModel, table=True):
    """
    Task model for assignment and todo management.

    Represents a task/assignment with priority, due date, estimated time,
    importance rating, course association, and completion status.

    Attributes:
        id: Unique task identifier (UUID)
        user_id: Foreign key to user who owns this task
        course_id: Optional foreign key to associated course
        title: Task title/name (required, max 200 chars)
        description: Optional detailed task description
        due_date: Optional task due date (UTC)
        priority: Task priority level (LOW/MEDIUM/HIGH)
        estimated_minutes: Optional estimated time to complete (in minutes)
        importance: Optional importance rating (1-5 scale, used by AI prioritization)
        completed: Whether task is completed
        created_at: Task creation timestamp (UTC)
        updated_at: Last task update timestamp (UTC)
        user: Relationship to task owner
        course: Relationship to associated course (optional)
    """

    __tablename__ = "tasks"

    # Primary Key
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True,
        nullable=False,
        description="Unique task identifier"
    )

    # Foreign Keys
    user_id: UUID = Field(
        foreign_key="users.id",
        nullable=False,
        index=True,
        description="Foreign key to user who owns this task"
    )

    course_id: Optional[UUID] = Field(
        default=None,
        foreign_key="courses.id",
        nullable=True,
        index=True,
        description="Optional foreign key to associated course"
    )

    # Task Fields
    title: str = Field(
        nullable=False,
        max_length=200,
        description="Task title/name (required)"
    )

    description: Optional[str] = Field(
        default=None,
        nullable=True,
        max_length=2000,
        description="Optional detailed task description"
    )

    due_date: Optional[datetime] = Field(
        default=None,
        nullable=True,
        index=True,
        description="Optional task due date (UTC)"
    )

    priority: TaskPriority = Field(
        default=TaskPriority.MEDIUM,
        nullable=False,
        index=True,
        description="Task priority level (LOW/MEDIUM/HIGH)"
    )

    estimated_minutes: Optional[int] = Field(
        default=None,
        nullable=True,
        ge=1,
        description="Optional estimated time to complete (in minutes, must be > 0)"
    )

    importance: Optional[int] = Field(
        default=None,
        nullable=True,
        ge=1,
        le=5,
        description="Optional importance rating (1-5 scale, used by AI prioritization)"
    )

    completed: bool = Field(
        default=False,
        nullable=False,
        index=True,
        description="Whether task is completed"
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
        description="Task creation timestamp (UTC)"
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
        sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)},
        description="Last task update timestamp (UTC)"
    )

    # Relationships
    user: "User" = Relationship(back_populates="tasks")
    course: Optional["Course"] = Relationship(back_populates="tasks")

    @field_validator("title", mode="before")
    @classmethod
    def validate_title_not_empty(cls, v: str) -> str:
        """Validate task title is not empty after stripping whitespace."""
        if not v or not v.strip():
            raise ValueError("Task title cannot be empty")
        v_stripped = v.strip()
        if len(v_stripped) > 200:
            raise ValueError("Task title cannot exceed 200 characters")
        return v_stripped

    @field_validator("description", mode="before")
    @classmethod
    def validate_description_length(cls, v: Optional[str]) -> Optional[str]:
        """Validate description length if provided."""
        if v is not None:
            if len(v) > 2000:
                raise ValueError("Task description cannot exceed 2000 characters")
            # Return None for empty descriptions
            v_stripped = v.strip() if isinstance(v, str) else v
            if not v_stripped:
                return None
            return v_stripped
        return v

    @field_validator("estimated_minutes", mode="before")
    @classmethod
    def validate_estimated_minutes_positive(cls, v: Optional[int]) -> Optional[int]:
        """Validate estimated minutes is positive if provided."""
        if v is not None and v <= 0:
            raise ValueError("Estimated minutes must be greater than 0")
        return v

    @field_validator("importance", mode="before")
    @classmethod
    def validate_importance_range(cls, v: Optional[int]) -> Optional[int]:
        """Validate importance is in 1-5 range if provided."""
        if v is not None and (v < 1 or v > 5):
            raise ValueError("Importance must be between 1 and 5")
        return v

    @field_validator("priority", mode="before")
    @classmethod
    def validate_priority_enum(cls, v: TaskPriority | str) -> TaskPriority:
        """Validate priority is a valid enum value."""
        if isinstance(v, str):
            try:
                return TaskPriority(v)
            except ValueError:
                raise ValueError(f"Priority must be one of: {', '.join([p.value for p in TaskPriority])}")
        return v

    class Config:
        """SQLModel configuration."""
        json_schema_extra = {
            "example": {
                "title": "Complete assignment 3",
                "description": "Finish the Python programming assignment",
                "due_date": "2025-12-20T23:59:59Z",
                "priority": "HIGH",
                "estimated_minutes": 120,
                "importance": 5,
                "completed": False
            }
        }
