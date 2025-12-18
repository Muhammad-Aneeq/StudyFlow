"""
Task repository for database operations.

Encapsulates all task-related database queries with proper authorization checks.
"""

from datetime import datetime
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.course import Course
from app.models.task import Task, TaskPriority
from app.schemas.task import TaskCreate, TaskUpdate


class TaskRepository:
    """
    Repository for Task database operations.

    All methods enforce row-level security by verifying user_id ownership.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize task repository with database session.

        Args:
            session: Async database session
        """
        self.session = session

    async def create_task(self, task_data: TaskCreate, user_id: UUID) -> Task:
        """
        Create a new task for the authenticated user.

        Args:
            task_data: Task creation data
            user_id: ID of the user creating the task

        Returns:
            Created task object

        Raises:
            ValueError: If course_id is provided but doesn't exist or doesn't belong to user
        """
        # Verify course ownership if course_id is provided
        if task_data.course_id:
            course = await self.session.get(Course, task_data.course_id)
            if not course or course.user_id != user_id:
                raise ValueError(
                    "Course not found or does not belong to the authenticated user"
                )

        # Create task instance
        task = Task(
            user_id=user_id,
            title=task_data.title,
            description=task_data.description,
            due_date=task_data.due_date,
            priority=task_data.priority,
            estimated_minutes=task_data.estimated_minutes,
            importance=task_data.importance,
            course_id=task_data.course_id,
        )

        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)

        # Eager load course relationship if present
        if task.course_id:
            await self.session.refresh(task, ["course"])

        return task

    async def get_task(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Get a single task by ID with ownership verification.

        Args:
            task_id: Task ID
            user_id: Authenticated user ID

        Returns:
            Task if found and owned by user, None otherwise
        """
        statement = (
            select(Task)
            .options(selectinload(Task.course))
            .where(Task.id == task_id, Task.user_id == user_id)
        )

        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_tasks(
        self,
        user_id: UUID,
        course_id: Optional[UUID] = None,
        priority: Optional[TaskPriority] = None,
        completed: Optional[bool] = None,
        due_date_from: Optional[datetime] = None,
        due_date_to: Optional[datetime] = None,
        sort_by: str = "created_at",
        sort_desc: bool = True,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Task], int]:
        """
        Get tasks with filtering, sorting, and pagination.

        Args:
            user_id: Authenticated user ID
            course_id: Filter by course ID (optional)
            priority: Filter by priority (optional)
            completed: Filter by completion status (optional)
            due_date_from: Filter tasks due after this date (optional)
            due_date_to: Filter tasks due before this date (optional)
            sort_by: Field to sort by (created_at, due_date, priority, title)
            sort_desc: Sort descending if True, ascending if False
            page: Page number (1-indexed)
            page_size: Number of items per page (max 100)

        Returns:
            Tuple of (tasks list, total count)
        """
        # Ensure page_size is within bounds
        page_size = min(page_size, 100)
        page = max(page, 1)

        # Base query with user_id filter
        statement = select(Task).where(Task.user_id == user_id)

        # Apply filters
        if course_id is not None:
            statement = statement.where(Task.course_id == course_id)

        if priority is not None:
            statement = statement.where(Task.priority == priority)

        if completed is not None:
            statement = statement.where(Task.completed == completed)

        if due_date_from is not None:
            statement = statement.where(Task.due_date >= due_date_from)

        if due_date_to is not None:
            statement = statement.where(Task.due_date <= due_date_to)

        # Count total matching tasks
        count_statement = select(func.count()).select_from(statement.subquery())
        total_result = await self.session.execute(count_statement)
        total = total_result.scalar_one()

        # Apply sorting
        sort_column = getattr(Task, sort_by, Task.created_at)
        if sort_desc:
            statement = statement.order_by(sort_column.desc())
        else:
            statement = statement.order_by(sort_column.asc())

        # Apply pagination
        offset = (page - 1) * page_size
        statement = statement.offset(offset).limit(page_size)

        # Eager load course relationship
        statement = statement.options(selectinload(Task.course))

        # Execute query
        result = await self.session.execute(statement)
        tasks = list(result.scalars().all())

        return tasks, total

    async def update_task(
        self, task_id: UUID, task_data: TaskUpdate, user_id: UUID
    ) -> Optional[Task]:
        """
        Update a task with ownership verification.

        Args:
            task_id: Task ID
            task_data: Task update data (only non-None fields are updated)
            user_id: Authenticated user ID

        Returns:
            Updated task if found and owned by user, None otherwise

        Raises:
            ValueError: If course_id is provided but doesn't exist or doesn't belong to user
        """
        # Get task with ownership verification
        task = await self.get_task(task_id, user_id)
        if not task:
            return None

        # Verify course ownership if course_id is being updated
        if task_data.course_id is not None:
            course = await self.session.get(Course, task_data.course_id)
            if not course or course.user_id != user_id:
                raise ValueError(
                    "Course not found or does not belong to the authenticated user"
                )

        # Update only provided fields
        update_data = task_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)

        # Update timestamp
        task.updated_at = datetime.now()

        await self.session.commit()
        await self.session.refresh(task)

        # Eager load course relationship if present
        if task.course_id:
            await self.session.refresh(task, ["course"])

        return task

    async def delete_task(self, task_id: UUID, user_id: UUID) -> bool:
        """
        Delete a task with ownership verification.

        Args:
            task_id: Task ID
            user_id: Authenticated user ID

        Returns:
            True if task was deleted, False if not found or not owned by user
        """
        task = await self.get_task(task_id, user_id)
        if not task:
            return False

        await self.session.delete(task)
        await self.session.commit()
        return True

    async def complete_task(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Mark a task as completed.

        Args:
            task_id: Task ID
            user_id: Authenticated user ID

        Returns:
            Updated task if found and owned by user, None otherwise
        """
        task = await self.get_task(task_id, user_id)
        if not task:
            return None

        task.completed = True
        task.updated_at = datetime.now()

        await self.session.commit()
        await self.session.refresh(task)

        # Eager load course relationship if present
        if task.course_id:
            await self.session.refresh(task, ["course"])

        return task
