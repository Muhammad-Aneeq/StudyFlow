"""
Tasks API router with CRUD operations, filtering, and activity logging.

All endpoints require JWT authentication and enforce row-level security.
Task operations are logged to activity stream for transparency.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.activity_stream_entry import EventType
from app.models.task import TaskPriority
from app.models.user import User
from app.repositories.activity_stream_repository import ActivityStreamRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskListResponse, TaskResponse, TaskUpdate

router = APIRouter()


async def log_activity(
    db: AsyncSession,
    user_id: UUID,
    event_type: EventType,
    description: str,
    task_id: Optional[UUID] = None,
    metadata: Optional[dict] = None,
) -> None:
    """
    Helper function to log activity without breaking main operations.

    Wraps activity logging in try/except to ensure failures don't affect task operations.

    Args:
        db: Database session
        user_id: User ID
        event_type: Event type
        description: Event description
        task_id: Optional task ID
        metadata: Optional metadata
    """
    try:
        activity_repo = ActivityStreamRepository(db)
        await activity_repo.create_entry(
            user_id=user_id,
            event_type=event_type,
            description=description,
            task_id=task_id,
            metadata=metadata or {},
        )
    except Exception as e:
        # Log error but don't raise - activity logging should never break task operations
        # TODO: Add proper logging
        print(f"Failed to log activity: {str(e)}")


@router.get(
    "/",
    response_model=TaskListResponse,
    summary="List tasks with filtering and pagination",
    description="Get all tasks for the authenticated user with optional filters for course, priority, completion status, and due date range. Supports sorting and pagination.",
)
async def list_tasks(
    course_id: Optional[UUID] = Query(None, description="Filter by course ID"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority (LOW/MEDIUM/HIGH)"),
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    due_date_from: Optional[datetime] = Query(None, description="Filter tasks due after this date (ISO 8601)"),
    due_date_to: Optional[datetime] = Query(None, description="Filter tasks due before this date (ISO 8601)"),
    sort_by: str = Query("created_at", description="Field to sort by (created_at, due_date, priority, title)"),
    sort_desc: bool = Query(True, description="Sort descending if true, ascending if false"),
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Number of items per page (max 100)"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskListResponse:
    """
    List tasks with filtering, sorting, and pagination.

    Authorization: Requires valid JWT access token.
    Only returns tasks owned by the authenticated user.

    Args:
        course_id: Optional course filter
        priority: Optional priority filter
        completed: Optional completion status filter
        due_date_from: Optional start date filter
        due_date_to: Optional end date filter
        sort_by: Field to sort by
        sort_desc: Sort direction
        page: Page number
        page_size: Items per page
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        Paginated list of tasks with metadata
    """
    user_id = current_user.id
    task_repo = TaskRepository(db)

    tasks, total = await task_repo.get_tasks(
        user_id=user_id,
        course_id=course_id,
        priority=priority,
        completed=completed,
        due_date_from=due_date_from,
        due_date_to=due_date_to,
        sort_by=sort_by,
        sort_desc=sort_desc,
        page=page,
        page_size=page_size,
    )

    # Convert tasks to response schema
    task_responses = [TaskResponse.model_validate(task) for task in tasks]

    # Calculate pagination metadata
    has_next = (page * page_size) < total

    return TaskListResponse(
        items=task_responses,
        total=total,
        page=page,
        page_size=page_size,
        has_next=has_next,
    )


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task for the authenticated user. Optionally associate with a course.",
)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskResponse:
    """
    Create a new task.

    Authorization: Requires valid JWT access token.
    Task is automatically assigned to the authenticated user.

    Args:
        task_data: Task creation data
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        Created task

    Raises:
        HTTPException 400: If course_id is invalid or doesn't belong to user
        HTTPException 422: If validation fails
    """
    user_id = current_user.id
    task_repo = TaskRepository(db)

    try:
        task = await task_repo.create_task(task_data, user_id)

        # Log task creation to activity stream (T198)
        await log_activity(
            db=db,
            user_id=user_id,
            event_type=EventType.TASK_CREATED,
            description=f"Created task: {task.title}",
            task_id=task.id,
            metadata={
                "task_title": task.title,
                "priority": task.priority.value,
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "estimated_minutes": task.estimated_minutes,
            },
        )

        return TaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a single task",
    description="Get task details by ID. Only accessible if task belongs to authenticated user.",
)
async def get_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskResponse:
    """
    Get a single task by ID.

    Authorization: Requires valid JWT access token.
    Only returns task if owned by authenticated user.

    Args:
        task_id: Task ID
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        Task details

    Raises:
        HTTPException 404: If task not found or not owned by user
    """
    user_id = current_user.id
    task_repo = TaskRepository(db)

    task = await task_repo.get_task(task_id, user_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or you do not have permission to access it",
        )

    return TaskResponse.model_validate(task)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
    description="Update task fields. Only fields provided in request body will be updated. Only accessible if task belongs to authenticated user.",
)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskResponse:
    """
    Update a task (partial update).

    Authorization: Requires valid JWT access token.
    Only updates task if owned by authenticated user.

    Args:
        task_id: Task ID
        task_data: Task update data (only non-null fields are updated)
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        Updated task

    Raises:
        HTTPException 400: If course_id is invalid or doesn't belong to user
        HTTPException 404: If task not found or not owned by user
        HTTPException 422: If validation fails
    """
    user_id = current_user.id
    task_repo = TaskRepository(db)

    try:
        task = await task_repo.update_task(task_id, task_data, user_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found or you do not have permission to access it",
            )

        # Log task update to activity stream (T198)
        # Build changes list for metadata
        changes = []
        update_data = task_data.model_dump(exclude_unset=True)
        for field in update_data.keys():
            changes.append(f"{field} updated")

        await log_activity(
            db=db,
            user_id=user_id,
            event_type=EventType.TASK_UPDATED,
            description=f"Updated task: {task.title}",
            task_id=task.id,
            metadata={
                "task_title": task.title,
                "changes": changes,
                "priority": task.priority.value,
            },
        )

        return TaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Delete a task by ID. Only accessible if task belongs to authenticated user.",
)
async def delete_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """
    Delete a task.

    Authorization: Requires valid JWT access token.
    Only deletes task if owned by authenticated user.

    Args:
        task_id: Task ID
        db: Database session
        current_user: Authenticated user from JWT

    Raises:
        HTTPException 404: If task not found or not owned by user
    """
    user_id = current_user.id
    task_repo = TaskRepository(db)

    # Get task before deletion to log its title
    task = await task_repo.get_task(task_id, user_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or you do not have permission to access it",
        )

    task_title = task.title  # Save title before deletion

    deleted = await task_repo.delete_task(task_id, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or you do not have permission to access it",
        )

    # Log task deletion to activity stream (T198)
    await log_activity(
        db=db,
        user_id=user_id,
        event_type=EventType.TASK_DELETED,
        description=f"Deleted task: {task_title}",
        task_id=task_id,
        metadata={
            "task_title": task_title,
        },
    )


@router.post(
    "/{task_id}/complete",
    response_model=TaskResponse,
    summary="Mark task as complete",
    description="Mark a task as completed. Only accessible if task belongs to authenticated user.",
)
async def complete_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskResponse:
    """
    Mark a task as completed.

    Authorization: Requires valid JWT access token.
    Only updates task if owned by authenticated user.

    Args:
        task_id: Task ID
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        Updated task with completed=True

    Raises:
        HTTPException 404: If task not found or not owned by user
    """
    user_id = current_user.id
    task_repo = TaskRepository(db)

    task = await task_repo.complete_task(task_id, user_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or you do not have permission to access it",
        )

    # Log task completion to activity stream (T198)
    await log_activity(
        db=db,
        user_id=user_id,
        event_type=EventType.TASK_COMPLETED,
        description=f"Completed task: {task.title}",
        task_id=task.id,
        metadata={
            "task_title": task.title,
            "completed_at": datetime.now().isoformat(),
        },
    )

    return TaskResponse.model_validate(task)
