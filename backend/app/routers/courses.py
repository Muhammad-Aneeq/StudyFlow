"""
Courses API router with CRUD operations.

All endpoints require JWT authentication and enforce row-level security.
"""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.repositories.course_repository import CourseRepository
from app.schemas.course import CourseCreate, CourseResponse, CourseUpdate
from app.schemas.task import TaskResponse

router = APIRouter()


@router.get(
    "/",
    response_model=List[CourseResponse],
    summary="List all courses",
    description="Get all courses for the authenticated user with task counts.",
)
async def list_courses(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[CourseResponse]:
    """
    List all courses for the authenticated user.

    Authorization: Requires valid JWT access token.
    Only returns courses owned by the authenticated user.

    Args:
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        List of courses with task counts
    """
    user_id = current_user.id
    course_repo = CourseRepository(db)

    courses_with_counts = await course_repo.get_courses(user_id)

    # Convert to response schema with task counts
    course_responses = []
    for course, task_count in courses_with_counts:
        course_dict = {
            "id": course.id,
            "user_id": course.user_id,
            "name": course.name,
            "color_hex": course.color_hex,
            "created_at": course.created_at,
            "updated_at": course.updated_at,
            "task_count": task_count,
        }
        course_responses.append(CourseResponse(**course_dict))

    return course_responses


@router.post(
    "/",
    response_model=CourseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new course",
    description="Create a new course for the authenticated user. Course name must be unique per user.",
)
async def create_course(
    course_data: CourseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CourseResponse:
    """
    Create a new course.

    Authorization: Requires valid JWT access token.
    Course is automatically assigned to the authenticated user.

    Args:
        course_data: Course creation data
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        Created course

    Raises:
        HTTPException 409: If course name already exists for user
        HTTPException 422: If validation fails
    """
    user_id = current_user.id
    course_repo = CourseRepository(db)

    try:
        course = await course_repo.create_course(course_data, user_id)

        # Add task_count (always 0 for new course)
        course_dict = {
            "id": course.id,
            "user_id": course.user_id,
            "name": course.name,
            "color_hex": course.color_hex,
            "created_at": course.created_at,
            "updated_at": course.updated_at,
            "task_count": 0,
        }
        return CourseResponse(**course_dict)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        )


@router.get(
    "/{course_id}",
    response_model=CourseResponse,
    summary="Get a single course",
    description="Get course details by ID. Only accessible if course belongs to authenticated user.",
)
async def get_course(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CourseResponse:
    """
    Get a single course by ID.

    Authorization: Requires valid JWT access token.
    Only returns course if owned by authenticated user.

    Args:
        course_id: Course ID
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        Course details with task count

    Raises:
        HTTPException 404: If course not found or not owned by user
    """
    user_id = current_user.id
    course_repo = CourseRepository(db)

    course = await course_repo.get_course(course_id, user_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found or you do not have permission to access it",
        )

    # Get task count for this course
    tasks = await course_repo.get_course_tasks(course_id, user_id)
    task_count = len(tasks) if tasks is not None else 0

    course_dict = {
        "id": course.id,
        "user_id": course.user_id,
        "name": course.name,
        "color_hex": course.color_hex,
        "created_at": course.created_at,
        "updated_at": course.updated_at,
        "task_count": task_count,
    }
    return CourseResponse(**course_dict)


@router.patch(
    "/{course_id}",
    response_model=CourseResponse,
    summary="Update a course",
    description="Update course fields. Only fields provided in request body will be updated. Only accessible if course belongs to authenticated user.",
)
async def update_course(
    course_id: UUID,
    course_data: CourseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CourseResponse:
    """
    Update a course (partial update).

    Authorization: Requires valid JWT access token.
    Only updates course if owned by authenticated user.

    Args:
        course_id: Course ID
        course_data: Course update data (only non-null fields are updated)
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        Updated course

    Raises:
        HTTPException 404: If course not found or not owned by user
        HTTPException 409: If new course name already exists for user
        HTTPException 422: If validation fails
    """
    user_id = current_user.id
    course_repo = CourseRepository(db)

    try:
        course = await course_repo.update_course(course_id, course_data, user_id)
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found or you do not have permission to access it",
            )

        # Get task count
        tasks = await course_repo.get_course_tasks(course_id, user_id)
        task_count = len(tasks) if tasks is not None else 0

        course_dict = {
            "id": course.id,
            "user_id": course.user_id,
            "name": course.name,
            "color_hex": course.color_hex,
            "created_at": course.created_at,
            "updated_at": course.updated_at,
            "task_count": task_count,
        }
        return CourseResponse(**course_dict)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        )


@router.delete(
    "/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a course",
    description="Delete a course by ID. All tasks in this course will have their course_id set to NULL. Only accessible if course belongs to authenticated user.",
)
async def delete_course(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """
    Delete a course.

    Authorization: Requires valid JWT access token.
    Only deletes course if owned by authenticated user.
    Tasks in this course will have their course_id set to NULL (handled by FK constraint).

    Args:
        course_id: Course ID
        db: Database session
        current_user: Authenticated user from JWT

    Raises:
        HTTPException 404: If course not found or not owned by user
    """
    user_id = current_user.id
    course_repo = CourseRepository(db)

    deleted = await course_repo.delete_course(course_id, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found or you do not have permission to access it",
        )


@router.get(
    "/{course_id}/tasks",
    response_model=List[TaskResponse],
    summary="Get all tasks in a course",
    description="Get all tasks associated with a specific course. Only accessible if course belongs to authenticated user.",
)
async def get_course_tasks(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[TaskResponse]:
    """
    Get all tasks for a specific course.

    Authorization: Requires valid JWT access token.
    Only returns tasks if course is owned by authenticated user.

    Args:
        course_id: Course ID
        db: Database session
        current_user: Authenticated user from JWT

    Returns:
        List of tasks in the course (sorted by due date, then created date)

    Raises:
        HTTPException 404: If course not found or not owned by user
    """
    user_id = current_user.id
    course_repo = CourseRepository(db)

    tasks = await course_repo.get_course_tasks(course_id, user_id)
    if tasks is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found or you do not have permission to access it",
        )

    return [TaskResponse.model_validate(task) for task in tasks]
