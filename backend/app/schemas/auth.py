"""
Authentication Pydantic schemas for request validation and response serialization.

Provides schemas for user registration, login, token responses, and user data.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    """
    User registration request schema.

    Validates email format and password strength requirements.
    """

    email: EmailStr = Field(
        ...,
        description="User email address (must be valid email format)",
        examples=["student@example.com"]
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="User password (minimum 8 characters)",
        examples=["SecurePass123!"]
    )

    @field_validator("email")
    @classmethod
    def validate_email_lowercase(cls, v: str) -> str:
        """Normalize email to lowercase."""
        return v.lower().strip()

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """
        Validate password meets minimum security requirements.

        Requirements:
        - At least 8 characters long
        - Not just whitespace
        """
        if not v or v.isspace():
            raise ValueError("Password cannot be empty or only whitespace")

        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")

        # Future enhancement: Check for complexity requirements
        # (uppercase, lowercase, numbers, special characters)

        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "student@example.com",
                    "password": "SecurePass123!"
                }
            ]
        }
    }


class LoginRequest(BaseModel):
    """
    User login request schema.

    Validates email and password for authentication.
    """

    email: EmailStr = Field(
        ...,
        description="User email address",
        examples=["student@example.com"]
    )
    password: str = Field(
        ...,
        description="User password",
        examples=["SecurePass123!"]
    )

    @field_validator("email")
    @classmethod
    def validate_email_lowercase(cls, v: str) -> str:
        """Normalize email to lowercase."""
        return v.lower().strip()

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "student@example.com",
                    "password": "SecurePass123!"
                }
            ]
        }
    }


class TokenResponse(BaseModel):
    """
    JWT token response schema.

    Returns access token, optional refresh token, and token type.
    Tokens are also set as HTTP-only cookies.
    """

    access_token: str = Field(
        ...,
        description="JWT access token (valid for 15 minutes)",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."]
    )
    refresh_token: Optional[str] = Field(
        None,
        description="JWT refresh token (valid for 7 days)",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."]
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (always 'bearer' for JWT)",
        examples=["bearer"]
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "token_type": "bearer"
                }
            ]
        }
    }


class UserResponse(BaseModel):
    """
    User response schema.

    Returns user information without sensitive fields (no hashed_password).
    Used for registration, login, and profile responses.
    """

    id: UUID = Field(
        ...,
        description="User unique identifier",
        examples=["123e4567-e89b-12d3-a456-426614174000"]
    )
    email: EmailStr = Field(
        ...,
        description="User email address",
        examples=["student@example.com"]
    )
    is_active: bool = Field(
        ...,
        description="Whether user account is active",
        examples=[True]
    )
    is_verified: bool = Field(
        ...,
        description="Whether user email has been verified",
        examples=[False]
    )
    created_at: datetime = Field(
        ...,
        description="Account creation timestamp (UTC)",
        examples=["2024-12-17T00:00:00Z"]
    )
    updated_at: datetime = Field(
        ...,
        description="Last account update timestamp (UTC)",
        examples=["2024-12-17T00:00:00Z"]
    )

    model_config = {
        "from_attributes": True,  # Enable ORM mode for SQLModel conversion
        "json_schema_extra": {
            "examples": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "email": "student@example.com",
                    "is_active": True,
                    "is_verified": False,
                    "created_at": "2024-12-17T00:00:00Z",
                    "updated_at": "2024-12-17T00:00:00Z"
                }
            ]
        }
    }


class UserUpdate(BaseModel):
    """
    User update request schema.

    Allows updating email and password (all fields optional).
    """

    email: Optional[EmailStr] = Field(
        None,
        description="New email address",
        examples=["newemail@example.com"]
    )
    password: Optional[str] = Field(
        None,
        min_length=8,
        max_length=128,
        description="New password (minimum 8 characters)",
        examples=["NewSecurePass123!"]
    )

    @field_validator("email")
    @classmethod
    def validate_email_lowercase(cls, v: Optional[str]) -> Optional[str]:
        """Normalize email to lowercase."""
        if v:
            return v.lower().strip()
        return v

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: Optional[str]) -> Optional[str]:
        """Validate password meets minimum security requirements."""
        if v is not None:
            if not v or v.isspace():
                raise ValueError("Password cannot be empty or only whitespace")

            if len(v) < 8:
                raise ValueError("Password must be at least 8 characters long")

        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "newemail@example.com",
                    "password": "NewSecurePass123!"
                }
            ]
        }
    }
