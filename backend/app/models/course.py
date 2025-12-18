"""
Course model for organizing tasks by subject/course.

Allows users to categorize tasks by course with custom colors for visual organization.
"""

from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional
from uuid import UUID, uuid4

from pydantic import field_validator
from sqlmodel import Field, Relationship, SQLModel, UniqueConstraint

if TYPE_CHECKING:
    from app.models.task import Task
    from app.models.user import User


class Course(SQLModel, table=True):
    """
    Course model for task categorization.

    Represents a course or subject that tasks can be associated with.
    Each course belongs to one user and has a unique name per user.

    Attributes:
        id: Unique course identifier (UUID)
        user_id: Foreign key to user who owns this course
        name: Course name (unique per user, e.g., "CS 101", "Math 201")
        color_hex: Hex color code for UI display (#RRGGBB format)
        created_at: Course creation timestamp (UTC)
        updated_at: Last course update timestamp (UTC)
        user: Relationship to course owner
        tasks: Relationship to tasks in this course
    """

    __tablename__ = "courses"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_user_course_name"),
    )

    # Primary Key
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True,
        nullable=False,
        description="Unique course identifier"
    )

    # Foreign Keys
    user_id: UUID = Field(
        foreign_key="users.id",
        nullable=False,
        index=True,
        description="Foreign key to user who owns this course"
    )

    # Course Fields
    name: str = Field(
        nullable=False,
        max_length=100,
        index=True,
        description="Course name (unique per user)"
    )

    color_hex: str = Field(
        nullable=False,
        max_length=7,
        default="#3B82F6",  # Default blue color
        description="Hex color code for UI display (#RRGGBB format)"
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
        description="Course creation timestamp (UTC)"
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
        sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)},
        description="Last course update timestamp (UTC)"
    )

    # Relationships
    user: "User" = Relationship(back_populates="courses")
    tasks: List["Task"] = Relationship(
        back_populates="course",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )

    @field_validator("name", mode="before")
    @classmethod
    def validate_name_not_empty(cls, v: str) -> str:
        """Validate course name is not empty after stripping whitespace."""
        if not v or not v.strip():
            raise ValueError("Course name cannot be empty")
        v_stripped = v.strip()
        if len(v_stripped) > 100:
            raise ValueError("Course name cannot exceed 100 characters")
        return v_stripped

    @field_validator("color_hex", mode="before")
    @classmethod
    def validate_color_hex_format(cls, v: str) -> str:
        """
        Validate color hex format (#RRGGBB).

        Args:
            v: Color hex string

        Returns:
            Validated uppercase hex color

        Raises:
            ValueError: If format is invalid
        """
        import re

        if not v:
            raise ValueError("Color hex cannot be empty")

        v_clean = v.strip().upper()

        # Validate format: #RRGGBB
        if not re.match(r"^#[0-9A-F]{6}$", v_clean):
            raise ValueError(
                "Color must be in #RRGGBB format (e.g., #3B82F6)"
            )

        return v_clean

    class Config:
        """SQLModel configuration."""
        json_schema_extra = {
            "example": {
                "name": "Computer Science 101",
                "color_hex": "#3B82F6"
            }
        }
