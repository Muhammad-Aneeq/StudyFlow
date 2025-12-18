"""
User model for authentication and authorization.

Represents a registered user in the StudyFlow application with authentication fields.
"""

from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID, uuid4

from pydantic import EmailStr, field_validator
from sqlmodel import Field, Relationship, SQLModel


class User(SQLModel, table=True):
    """
    User model for authentication and user management.

    Stores user account information including credentials, profile data,
    and account status flags.

    Attributes:
        id: Unique user identifier (UUID)
        email: User email address (unique, used for login)
        hashed_password: Bcrypt hashed password (never expose in responses)
        is_active: Whether user account is active (for soft deletes)
        is_verified: Whether user email has been verified
        created_at: Account creation timestamp (UTC)
        updated_at: Last account update timestamp (UTC)
        tasks: Relationship to user's tasks
        courses: Relationship to user's courses
    """

    __tablename__ = "users"

    # Primary Key
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True,
        nullable=False,
        description="Unique user identifier"
    )

    # Authentication Fields
    email: EmailStr = Field(
        unique=True,
        index=True,
        nullable=False,
        max_length=255,
        description="User email address (unique, used for login)"
    )

    hashed_password: str = Field(
        nullable=False,
        max_length=255,
        description="Bcrypt hashed password (never expose in responses)"
    )

    # Account Status Fields
    is_active: bool = Field(
        default=True,
        nullable=False,
        description="Whether user account is active"
    )

    is_verified: bool = Field(
        default=False,
        nullable=False,
        description="Whether user email has been verified"
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
        description="Account creation timestamp (UTC)"
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
        sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc).replace(tzinfo=None)},
        description="Last account update timestamp (UTC)"
    )

    # Relationships
    tasks: List["Task"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )

    courses: List["Course"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )

    @field_validator("email")
    @classmethod
    def validate_email_not_empty(cls, v: str) -> str:
        """Validate email is not empty after stripping whitespace."""
        if not v or not v.strip():
            raise ValueError("Email cannot be empty")
        return v.strip().lower()

    class Config:
        """SQLModel configuration."""
        json_schema_extra = {
            "example": {
                "email": "student@example.com",
                "is_active": True,
                "is_verified": True
            }
        }
