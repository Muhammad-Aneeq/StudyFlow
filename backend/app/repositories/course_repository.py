"""
Course repository for database operations.

Encapsulates all course-related database queries with proper authorization checks.
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.task import Task
from app.schemas.course import CourseCreate, CourseUpdate


class CourseRepository:
    """
    Repository for Course database operations.

    All methods enforce row-level security by verifying user_id ownership.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize course repository with database session.

        Args:
            session: Async database session
        """
        self.session = session

    async def create_course(self, course_data: CourseCreate, user_id: UUID) -> Course:
        """
        Create a new course for the authenticated user.

        Args:
            course_data: Course creation data
            user_id: ID of the user creating the course

        Returns:
            Created course object

        Raises:
            ValueError: If course name already exists for this user
        """
        # Create course instance
        course = Course(
            user_id=user_id,
            name=course_data.name,
            color_hex=course_data.color_hex,
        )

        self.session.add(course)

        try:
            await self.session.commit()
            await self.session.refresh(course)
            return course
        except IntegrityError as e:
            await self.session.rollback()
            # Check if it's a unique constraint violation on name
            if "uq_user_course_name" in str(e.orig):
                raise ValueError(
                    f"Course with name '{course_data.name}' already exists for this user"
                )
            raise

    async def get_course(self, course_id: UUID, user_id: UUID) -> Optional[Course]:
        """
        Get a single course by ID with ownership verification.

        Args:
            course_id: Course ID
            user_id: Authenticated user ID

        Returns:
            Course if found and owned by user, None otherwise
        """
        statement = select(Course).where(
            Course.id == course_id, Course.user_id == user_id
        )

        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_courses(self, user_id: UUID) -> List[tuple[Course, int]]:
        """
        Get all courses for a user with task counts.

        Args:
            user_id: Authenticated user ID

        Returns:
            List of tuples (course, task_count)
        """
        # Query courses with task counts using subquery
        task_count_subquery = (
            select(func.count(Task.id))
            .where(Task.course_id == Course.id)
            .correlate(Course)
            .scalar_subquery()
        )

        statement = (
            select(Course, task_count_subquery.label("task_count"))
            .where(Course.user_id == user_id)
            .order_by(Course.name)
        )

        result = await self.session.execute(statement)
        courses_with_counts = result.all()

        return courses_with_counts

    async def update_course(
        self, course_id: UUID, course_data: CourseUpdate, user_id: UUID
    ) -> Optional[Course]:
        """
        Update a course with ownership verification.

        Args:
            course_id: Course ID
            course_data: Course update data (only non-None fields are updated)
            user_id: Authenticated user ID

        Returns:
            Updated course if found and owned by user, None otherwise

        Raises:
            ValueError: If new course name already exists for this user
        """
        # Get course with ownership verification
        course = await self.get_course(course_id, user_id)
        if not course:
            return None

        # Update only provided fields
        update_data = course_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(course, field, value)

        try:
            await self.session.commit()
            await self.session.refresh(course)
            return course
        except IntegrityError as e:
            await self.session.rollback()
            # Check if it's a unique constraint violation on name
            if "uq_user_course_name" in str(e.orig):
                raise ValueError(
                    f"Course with name '{course_data.name}' already exists for this user"
                )
            raise

    async def delete_course(self, course_id: UUID, user_id: UUID) -> bool:
        """
        Delete a course with ownership verification.

        Cascades delete to all tasks in the course (handled by database FK constraint).

        Args:
            course_id: Course ID
            user_id: Authenticated user ID

        Returns:
            True if course was deleted, False if not found or not owned by user
        """
        course = await self.get_course(course_id, user_id)
        if not course:
            return False

        await self.session.delete(course)
        await self.session.commit()
        return True

    async def get_course_tasks(self, course_id: UUID, user_id: UUID) -> Optional[List[Task]]:
        """
        Get all tasks for a specific course with ownership verification.

        Args:
            course_id: Course ID
            user_id: Authenticated user ID

        Returns:
            List of tasks if course found and owned by user, None otherwise
        """
        # First verify course ownership
        course = await self.get_course(course_id, user_id)
        if not course:
            return None

        # Get tasks for this course
        statement = (
            select(Task)
            .where(Task.course_id == course_id, Task.user_id == user_id)
            .order_by(Task.due_date.asc().nulls_last(), Task.created_at.desc())
        )

        result = await self.session.execute(statement)
        tasks = list(result.scalars().all())

        return tasks
