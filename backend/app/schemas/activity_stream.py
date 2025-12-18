"""
Activity Stream Pydantic schemas for request/response validation.

Provides type-safe schemas for activity stream API endpoints.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.activity_stream_entry import EventType


class ActivityEntryResponse(BaseModel):
    """
    Response schema for a single activity stream entry.

    Represents a logged event with all metadata for display in activity feed.

    Attributes:
        id: Unique entry identifier
        user_id: User who owns this activity
        task_id: Optional associated task
        event_type: Type of event (EventType enum)
        description: Human-readable event description
        metadata: Event-specific context data
        created_at: Event timestamp (UTC)
    """

    id: UUID = Field(description="Unique entry identifier")
    user_id: UUID = Field(description="User who owns this activity")
    task_id: Optional[UUID] = Field(default=None, description="Optional associated task")
    event_type: EventType = Field(description="Type of event")
    description: str = Field(description="Human-readable event description")
    metadata: Dict[str, Any] = Field(default={}, description="Event-specific context data")
    created_at: datetime = Field(description="Event timestamp (UTC)")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": "123e4567-e89b-12d3-a456-426614174001",
                "task_id": "123e4567-e89b-12d3-a456-426614174002",
                "event_type": "task_created",
                "description": "Created task: Complete Python assignment",
                "metadata": {
                    "task_title": "Complete Python assignment",
                    "priority": "high",
                    "due_date": "2025-12-20T23:59:59Z"
                },
                "created_at": "2025-12-16T10:30:00Z"
            }
        }
    )


class ActivityListResponse(BaseModel):
    """
    Response schema for paginated activity stream list.

    Provides list of activity entries with pagination metadata.

    Attributes:
        entries: List of activity entries for current page
        total: Total number of entries matching filters
        page: Current page number (1-indexed)
        page_size: Number of entries per page
        has_next: Whether there are more pages available
    """

    entries: List[ActivityEntryResponse] = Field(description="List of activity entries")
    total: int = Field(description="Total number of entries matching filters")
    page: int = Field(description="Current page number (1-indexed)")
    page_size: int = Field(description="Number of entries per page")
    has_next: bool = Field(description="Whether there are more pages available")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "entries": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "user_id": "123e4567-e89b-12d3-a456-426614174001",
                        "task_id": "123e4567-e89b-12d3-a456-426614174002",
                        "event_type": "task_created",
                        "description": "Created task: Complete Python assignment",
                        "metadata": {
                            "task_title": "Complete Python assignment",
                            "priority": "high"
                        },
                        "created_at": "2025-12-16T10:30:00Z"
                    }
                ],
                "total": 42,
                "page": 1,
                "page_size": 50,
                "has_next": False
            }
        }
    )
