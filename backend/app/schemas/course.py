"""
Pydantic schemas for Course API requests and responses.

Separates request validation, update operations, and response serialization.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class CourseBase(BaseModel):
    """Base course schema with common fields."""

    name: str = Field(..., min_length=1, max_length=100, description="Course name (required)")
    color_hex: str = Field(..., min_length=7, max_length=7, description="Hex color code (#RRGGBB)")

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate course name is not empty after stripping whitespace."""
        v = v.strip()
        if not v:
            raise ValueError("Course name cannot be empty or whitespace only")
        return v

    @field_validator("color_hex")
    @classmethod
    def validate_color_hex(cls, v: str) -> str:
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

        v = v.strip().upper()

        # Validate format: #RRGGBB
        if not re.match(r"^#[0-9A-F]{6}$", v):
            raise ValueError(
                "Color must be in #RRGGBB format (e.g., #3B82F6). "
                "Use 6 hexadecimal characters after #"
            )

        return v


class CourseCreate(CourseBase):
    """
    Schema for creating a new course.

    Excludes: id, user_id (set from authenticated user), timestamps.
    """

    pass

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "name": "Computer Science 101",
                "color_hex": "#3B82F6"
            }
        }


class CourseUpdate(BaseModel):
    """
    Schema for updating an existing course.

    All fields are optional to support partial updates.
    """

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    color_hex: Optional[str] = Field(None, min_length=7, max_length=7)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        """Validate course name is not empty if provided."""
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("Course name cannot be empty or whitespace only")
        return v

    @field_validator("color_hex")
    @classmethod
    def validate_color_hex(cls, v: Optional[str]) -> Optional[str]:
        """Validate color hex format if provided."""
        if v is not None:
            import re

            v = v.strip().upper()

            if not re.match(r"^#[0-9A-F]{6}$", v):
                raise ValueError(
                    "Color must be in #RRGGBB format (e.g., #3B82F6). "
                    "Use 6 hexadecimal characters after #"
                )

        return v

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "name": "CS 101 - Intro to Programming",
                "color_hex": "#10B981"
            }
        }


class CourseResponse(BaseModel):
    """
    Schema for course API responses.

    Includes all course fields plus computed task_count.
    """

    id: UUID = Field(..., description="Course ID")
    user_id: UUID = Field(..., description="Owner user ID")
    name: str = Field(..., description="Course name")
    color_hex: str = Field(..., description="Course color (#RRGGBB)")
    created_at: datetime = Field(..., description="Creation timestamp (UTC)")
    updated_at: datetime = Field(..., description="Last update timestamp (UTC)")
    task_count: int = Field(0, ge=0, description="Number of tasks in this course")

    class Config:
        """Pydantic model configuration."""
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "770e8400-e29b-41d4-a716-446655440002",
                "user_id": "660e8400-e29b-41d4-a716-446655440001",
                "name": "Computer Science 101",
                "color_hex": "#3B82F6",
                "created_at": "2025-12-16T10:00:00Z",
                "updated_at": "2025-12-16T10:00:00Z",
                "task_count": 5
            }
        }
