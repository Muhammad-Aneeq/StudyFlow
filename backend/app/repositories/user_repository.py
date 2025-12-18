"""
User repository for database operations on User model.

Provides data access layer for user CRUD operations and authentication queries.
"""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    """
    Repository for User model database operations.

    Encapsulates all database queries related to users.
    Uses async SQLAlchemy sessions for non-blocking database operations.

    Attributes:
        db: Async database session for executing queries
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize UserRepository with database session.

        Args:
            db: Async database session
        """
        self.db = db

    async def create_user(self, email: str, hashed_password: str) -> User:
        """
        Create a new user account.

        Args:
            email: User email address (unique)
            hashed_password: Bcrypt hashed password

        Returns:
            Created User instance with generated ID and timestamps

        Raises:
            IntegrityError: If email already exists (unique constraint violation)

        Example:
            >>> repo = UserRepository(db)
            >>> user = await repo.create_user("test@example.com", hashed_pwd)
            >>> print(user.id, user.email)
        """
        user = User(
            email=email,
            hashed_password=hashed_password,
            is_active=True,
            is_verified=False,  # Require email verification
        )

        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        return user

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User UUID

        Returns:
            User instance if found, None otherwise

        Example:
            >>> user = await repo.get_by_id(user_id)
            >>> if user:
            >>>     print(user.email)
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email address.

        Email lookup is case-insensitive (emails are normalized to lowercase).

        Args:
            email: User email address

        Returns:
            User instance if found, None otherwise

        Example:
            >>> user = await repo.get_by_email("test@example.com")
            >>> if user:
            >>>     print(user.id, user.is_active)
        """
        # Normalize email to lowercase for case-insensitive lookup
        normalized_email = email.lower().strip()

        result = await self.db.execute(
            select(User).where(User.email == normalized_email)
        )
        return result.scalar_one_or_none()

    async def update_user(self, user_id: UUID, **kwargs) -> Optional[User]:
        """
        Update user fields.

        Args:
            user_id: User UUID
            **kwargs: Fields to update (email, hashed_password, is_active, is_verified)

        Returns:
            Updated User instance if found, None if user doesn't exist

        Example:
            >>> user = await repo.update_user(
            >>>     user_id,
            >>>     is_verified=True,
            >>>     email="newemail@example.com"
            >>> )
        """
        user = await self.get_by_id(user_id)
        if not user:
            return None

        # Update only provided fields
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)

        await self.db.commit()
        await self.db.refresh(user)

        return user

    async def delete_user(self, user_id: UUID) -> bool:
        """
        Delete user account (hard delete).

        For soft deletes, use update_user(user_id, is_active=False) instead.

        Args:
            user_id: User UUID

        Returns:
            True if user was deleted, False if user not found

        Example:
            >>> deleted = await repo.delete_user(user_id)
            >>> if deleted:
            >>>     print("User deleted successfully")
        """
        user = await self.get_by_id(user_id)
        if not user:
            return False

        await self.db.delete(user)
        await self.db.commit()

        return True

    async def verify_user_email(self, user_id: UUID) -> Optional[User]:
        """
        Mark user email as verified.

        Convenience method for email verification flow.

        Args:
            user_id: User UUID

        Returns:
            Updated User instance if found, None if user doesn't exist

        Example:
            >>> user = await repo.verify_user_email(user_id)
            >>> if user:
            >>>     print(f"User {user.email} verified")
        """
        return await self.update_user(user_id, is_verified=True)

    async def deactivate_user(self, user_id: UUID) -> Optional[User]:
        """
        Deactivate user account (soft delete).

        Inactive users cannot log in or access protected routes.

        Args:
            user_id: User UUID

        Returns:
            Updated User instance if found, None if user doesn't exist

        Example:
            >>> user = await repo.deactivate_user(user_id)
            >>> if user:
            >>>     print(f"User {user.email} deactivated")
        """
        return await self.update_user(user_id, is_active=False)

    async def activate_user(self, user_id: UUID) -> Optional[User]:
        """
        Activate user account.

        Reactivate previously deactivated user.

        Args:
            user_id: User UUID

        Returns:
            Updated User instance if found, None if user doesn't exist

        Example:
            >>> user = await repo.activate_user(user_id)
            >>> if user:
            >>>     print(f"User {user.email} activated")
        """
        return await self.update_user(user_id, is_active=True)
