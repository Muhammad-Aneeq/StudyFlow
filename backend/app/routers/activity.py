"""
Activity Stream API router for retrieving user activity history.

Provides endpoints for viewing recent platform events and user actions.
All endpoints require JWT authentication and enforce row-level security.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.activity_stream_entry import EventType
from app.models.user import User
from app.repositories.activity_stream_repository import ActivityStreamRepository
from app.schemas.activity_stream import ActivityEntryResponse, ActivityListResponse

router = APIRouter()


@router.get(
    "/",
    response_model=ActivityListResponse,
    summary="Get user's recent activity",
    description="""
    Get recent activity stream entries for the authenticated user.

    Returns a chronological list of all platform events including:
    - Task events (created, updated, completed, deleted)
    - AI agent actions (Strategist analysis, Timekeeper scheduling)
    - System notifications (deadline reminders, overdue alerts)

    Supports filtering by event types and time range, with pagination for large result sets.
    Entries are ordered by created_at DESC (newest first).
    """,
)
async def get_activity_stream(
    limit: int = Query(
        50,
        ge=1,
        le=100,
        description="Maximum number of entries to return (1-100)"
    ),
    offset: int = Query(
        0,
        ge=0,
        description="Number of entries to skip for pagination"
    ),
    event_types: Optional[List[EventType]] = Query(
        None,
        description="""
        Filter by specific event types. Can specify multiple types.
        Available types: task_created, task_updated, task_completed, task_deleted,
        strategist_analysis, timekeeper_schedule, deadline_reminder, overdue_alert
        """
    ),
    days: int = Query(
        7,
        ge=0,
        description="""
        Number of days to look back (0 = all time).
        Default is 7 days to show recent activity.
        """
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ActivityListResponse:
    """
    Get activity stream entries for authenticated user.

    Authorization: Requires valid JWT access token.
    Only returns activity entries owned by the authenticated user.

    Query Parameters:
        limit: Max entries to return (1-100, default 50)
        offset: Skip N entries for pagination (default 0)
        event_types: Filter by event type(s) - can specify multiple
        days: Number of days to look back (0 = all time, default 7)

    Returns:
        Paginated list of activity entries with metadata

    Example:
        GET /api/v1/activity?limit=20&event_types=task_created&event_types=task_completed&days=7
    """
    user_id = current_user.id
    activity_repo = ActivityStreamRepository(db)

    # Get activity entries with filtering
    entries = await activity_repo.get_by_user(
        user_id=user_id,
        limit=limit,
        offset=offset,
        event_types=event_types,
        days=days,
    )

    # Get total count for pagination
    total = await activity_repo.count_by_user(
        user_id=user_id,
        event_types=event_types,
        days=days,
    )

    # Convert to response schemas
    entry_responses = [
        ActivityEntryResponse.model_validate(entry) for entry in entries
    ]

    # Calculate pagination metadata
    has_next = (offset + limit) < total

    return ActivityListResponse(
        entries=entry_responses,
        total=total,
        page=(offset // limit) + 1,  # Convert offset to 1-indexed page
        page_size=limit,
        has_next=has_next,
    )
