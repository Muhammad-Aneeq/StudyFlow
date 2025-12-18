"""
FastAPI dependency injection helpers.

Provides reusable dependencies for database sessions and authentication.
"""

from typing import AsyncGenerator, Optional
from uuid import UUID

from fastapi import Cookie, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.security import verify_token

# HTTP Bearer token extractor
bearer_scheme = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Get database session dependency.

    Yields async database session for request lifecycle.
    Session is automatically closed after request completes.

    Usage:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            ...

    Yields:
        AsyncSession: Database session
    """
    async for session in get_session():
        yield session


async def get_current_user(
    access_token: Optional[str] = Cookie(None),
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get current authenticated user from JWT token.

    Supports two authentication methods (in priority order):
    1. HTTP-only cookie (access_token) - preferred for browser clients
    2. Authorization header (Bearer token) - for API clients

    Validates JWT token and retrieves user from database.

    Args:
        access_token: JWT access token from HTTP-only cookie
        credentials: HTTP Bearer token credentials from Authorization header
        db: Database session

    Returns:
        User: Authenticated user instance from database

    Raises:
        HTTPException: 401 if token is missing, invalid, expired, or user not found

    Usage:
        @app.get("/protected")
        async def protected_route(current_user: User = Depends(get_current_user)):
            user_id = current_user.id
            email = current_user.email
            ...
    """
    # Try to get token from cookie first (preferred for browsers)
    token = access_token

    # If no cookie, try Authorization header (for API clients)
    if not token and credentials:
        token = credentials.credentials

    # If no token found in either location, return 401
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please provide a valid access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify and decode token
    payload = verify_token(token, token_type="access")

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user ID from token
    user_id_str: Optional[str] = payload.get("sub")

    if user_id_str is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload. Token does not contain user information.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Parse UUID
    try:
        user_id = UUID(user_id_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload. User ID format is invalid.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive. Please contact support.",
        )

    return user


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Get current authenticated and active user.

    Alias for get_current_user (already checks is_active flag).
    Kept for backwards compatibility and semantic clarity.

    Args:
        current_user: Current user from get_current_user dependency

    Returns:
        User: Active user instance

    Raises:
        HTTPException: 403 if user account is inactive

    Usage:
        @app.get("/admin")
        async def admin_route(current_user: User = Depends(get_current_active_user)):
            ...
    """
    # get_current_user already checks is_active, so just pass through
    return current_user
