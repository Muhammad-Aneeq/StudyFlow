"""
Pydantic schemas for Task API requests and responses.

Separates request validation, update operations, and response serialization.
"""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.models.task import TaskPriority


class TaskBase(BaseModel):
    """Base task schema with common fields."""

    title: str = Field(..., min_length=1, max_length=200, description="Task title (required)")
    description: Optional[str] = Field(None, max_length=2000, description="Task description (optional)")
    due_date: Optional[datetime] = Field(None, description="Task due date in UTC (optional)")
    priority: TaskPriority = Field(TaskPriority.MEDIUM, description="Task priority (LOW/MEDIUM/HIGH)")
    estimated_minutes: Optional[int] = Field(None, gt=0, description="Estimated time in minutes (must be > 0)")
    importance: Optional[int] = Field(None, ge=1, le=5, description="Importance rating 1-5 (optional)")
    course_id: Optional[UUID] = Field(None, description="Associated course ID (optional)")

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        """Validate title is not empty after stripping whitespace."""
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty or whitespace only")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        """Strip whitespace and return None for empty descriptions."""
        if v is not None:
            v = v.strip()
            if not v:
                return None
        return v


class TaskCreate(TaskBase):
    """
    Schema for creating a new task.

    Excludes: id, user_id (set from authenticated user), completed, timestamps.
    All fields from TaskBase are inherited.
    """

    pass

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "title": "Complete assignment 3",
                "description": "Finish the Python programming assignment",
                "due_date": "2025-12-20T23:59:59Z",
                "priority": "HIGH",
                "estimated_minutes": 120,
                "importance": 5,
                "course_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class TaskUpdate(BaseModel):
    """
    Schema for updating an existing task.

    All fields are optional to support partial updates.
    Includes completed field for task completion toggling.
    """

    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    due_date: Optional[datetime] = None
    priority: Optional[TaskPriority] = None
    estimated_minutes: Optional[int] = Field(None, gt=0)
    importance: Optional[int] = Field(None, ge=1, le=5)
    course_id: Optional[UUID] = None
    completed: Optional[bool] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: Optional[str]) -> Optional[str]:
        """Validate title is not empty if provided."""
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("Title cannot be empty or whitespace only")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        """Strip whitespace and return None for empty descriptions."""
        if v is not None:
            v = v.strip()
            if not v:
                return None
        return v

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "title": "Complete assignment 3 (updated)",
                "completed": True
            }
        }


class CourseInfo(BaseModel):
    """
    Minimal course information for task responses.

    Used to avoid circular imports and provide only necessary course details.
    """

    id: UUID = Field(..., description="Course ID")
    name: str = Field(..., description="Course name")
    color_hex: str = Field(..., description="Course color in #RRGGBB format")

    class Config:
        """Pydantic model configuration."""
        from_attributes = True


class TaskResponse(BaseModel):
    """
    Schema for task API responses.

    Includes all task fields plus related course information if applicable.
    Excludes sensitive user information beyond user_id.
    """

    id: UUID = Field(..., description="Task ID")
    user_id: UUID = Field(..., description="Owner user ID")
    course_id: Optional[UUID] = Field(None, description="Associated course ID")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    due_date: Optional[datetime] = Field(None, description="Task due date (UTC)")
    priority: TaskPriority = Field(..., description="Task priority")
    estimated_minutes: Optional[int] = Field(None, description="Estimated time in minutes")
    importance: Optional[int] = Field(None, description="Importance rating 1-5")
    completed: bool = Field(..., description="Whether task is completed")
    created_at: datetime = Field(..., description="Creation timestamp (UTC)")
    updated_at: datetime = Field(..., description="Last update timestamp (UTC)")
    course: Optional[CourseInfo] = Field(None, description="Associated course info (if applicable)")

    class Config:
        """Pydantic model configuration."""
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "user_id": "660e8400-e29b-41d4-a716-446655440001",
                "course_id": "770e8400-e29b-41d4-a716-446655440002",
                "title": "Complete assignment 3",
                "description": "Finish the Python programming assignment",
                "due_date": "2025-12-20T23:59:59Z",
                "priority": "HIGH",
                "estimated_minutes": 120,
                "importance": 5,
                "completed": False,
                "created_at": "2025-12-16T10:00:00Z",
                "updated_at": "2025-12-16T10:00:00Z",
                "course": {
                    "id": "770e8400-e29b-41d4-a716-446655440002",
                    "name": "Computer Science 101",
                    "color_hex": "#3B82F6"
                }
            }
        }


class TaskListResponse(BaseModel):
    """
    Schema for paginated task list responses.

    Provides pagination metadata along with task items.
    """

    items: List[TaskResponse] = Field(..., description="List of tasks")
    total: int = Field(..., ge=0, description="Total number of tasks matching filters")
    page: int = Field(..., ge=1, description="Current page number")
    page_size: int = Field(..., ge=1, le=100, description="Number of items per page")
    has_next: bool = Field(..., description="Whether there are more pages")

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "user_id": "660e8400-e29b-41d4-a716-446655440001",
                        "title": "Complete assignment 3",
                        "priority": "HIGH",
                        "completed": False,
                        "created_at": "2025-12-16T10:00:00Z",
                        "updated_at": "2025-12-16T10:00:00Z"
                    }
                ],
                "total": 42,
                "page": 1,
                "page_size": 20,
                "has_next": True
            }
        }
