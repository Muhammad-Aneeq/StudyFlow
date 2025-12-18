# Better Auth Full-Stack Implementation Guide

A comprehensive reference for implementing production-grade authentication using Better Auth in full-stack applications with FastAPI backend and Next.js frontend, covering user management, session handling, security best practices, and OAuth integration.

---

## Table of Contents

1. [Introduction to Better Auth](#introduction-to-better-auth)
2. [Backend Setup (FastAPI + Python)](#backend-setup-fastapi--python)
3. [User Model & Database Schema](#user-model--database-schema)
4. [Password Security](#password-security)
5. [JWT Token Management](#jwt-token-management)
6. [Authentication Endpoints](#authentication-endpoints)
7. [Authentication Dependencies](#authentication-dependencies)
8. [Frontend Setup (Next.js)](#frontend-setup-nextjs)
9. [Session Management](#session-management)
10. [Authorization Patterns](#authorization-patterns)
11. [Security Best Practices](#security-best-practices)
12. [User Profile Management](#user-profile-management)
13. [Common Integration Patterns](#common-integration-patterns)
14. [Error Handling](#error-handling)
15. [OAuth Integration](#oauth-integration)
16. [Common Pitfalls to Avoid](#common-pitfalls-to-avoid)
17. [Decision Trees](#decision-trees)
18. [Complete Examples](#complete-examples)

---

## Introduction to Better Auth

### What is Better Auth?

Better Auth is a modern authentication library designed for full-stack applications with built-in support for:

- **Session-based & JWT authentication** - Flexible token strategies
- **OAuth providers** - Google, GitHub, and more
- **Email verification** - Secure account activation
- **Password reset** - Secure password recovery flows
- **Multi-factor authentication** - Enhanced security
- **Rate limiting** - Brute-force protection

**Key Benefits:**
- Type-safe API with TypeScript/Python type hints
- Production-ready security defaults
- Flexible token storage (cookies, localStorage, headers)
- Built-in CSRF protection
- Automatic token refresh

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Next.js Frontend                      │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  Auth Context Provider (Token Management)             │  │
│  │  ├─ Login/Register Forms                              │  │
│  │  ├─ Protected Routes (Middleware)                     │  │
│  │  └─ Automatic Token Refresh                           │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                   HTTP Requests (JSON)
                   Authorization: Bearer <token>
                            │
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Backend                         │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  Authentication Layer                                  │  │
│  │  ├─ JWT Token Generation & Validation                 │  │
│  │  ├─ Password Hashing (bcrypt/Argon2)                  │  │
│  │  ├─ Auth Dependencies (get_current_user)              │  │
│  │  └─ Protected Endpoints                               │  │
│  └───────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  Database (SQLModel/PostgreSQL)                        │  │
│  │  └─ Users, Sessions, Tokens                           │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Backend Setup (FastAPI + Python)

### Installation

```bash
# Core dependencies
pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt] python-multipart

# Database (choose one)
pip install sqlmodel  # For SQLModel ORM
pip install sqlalchemy psycopg2-binary  # For PostgreSQL

# Additional utilities
pip install pydantic[email]  # Email validation
pip install python-decouple  # Environment variables
```

**Optional but recommended:**
```bash
pip install argon2-cffi  # More secure password hashing
pip install redis  # Token blacklisting
pip install slowapi  # Rate limiting
```

### Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app instance
│   ├── config.py               # Settings and environment variables
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py             # User database model
│   │   └── token.py            # Token models
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py             # Auth request/response schemas
│   │   └── user.py             # User schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py     # Authentication business logic
│   │   └── email_service.py    # Email sending
│   ├── routers/
│   │   ├── __init__.py
│   │   └── auth.py             # Auth endpoints
│   ├── dependencies/
│   │   ├── __init__.py
│   │   └── auth.py             # Auth dependencies
│   └── core/
│       ├── __init__.py
│       ├── security.py         # JWT, password hashing
│       └── database.py         # Database connection
├── .env
└── requirements.txt
```

### Configuration (config.py)

```python
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "My App"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str

    # Security
    SECRET_KEY: str  # openssl rand -hex 32
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    # Email (optional)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None

    # OAuth (optional)
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GITHUB_CLIENT_ID: Optional[str] = None
    GITHUB_CLIENT_SECRET: Optional[str] = None

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
```

### Environment Variables (.env)

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/myapp

# Security (generate with: openssl rand -hex 32)
SECRET_KEY=your-super-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000","https://myapp.com"]

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAILS_FROM_EMAIL=noreply@myapp.com

# OAuth (optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
```

---

## User Model & Database Schema

### SQLModel User Model

```python
# app/models/user.py
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


class User(SQLModel, table=True):
    """User database model with authentication fields."""

    __tablename__ = "users"

    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # Authentication
    email: str = Field(unique=True, index=True, max_length=255)
    hashed_password: str = Field(max_length=255)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    is_superuser: bool = Field(default=False)

    # Profile
    full_name: Optional[str] = Field(default=None, max_length=255)
    avatar_url: Optional[str] = Field(default=None, max_length=500)

    # OAuth
    oauth_provider: Optional[str] = Field(default=None, max_length=50)  # "google", "github"
    oauth_id: Optional[str] = Field(default=None, max_length=255)

    # Security
    failed_login_attempts: int = Field(default=0)
    locked_until: Optional[datetime] = Field(default=None)
    last_login: Optional[datetime] = Field(default=None)

    # Email verification
    email_verification_token: Optional[str] = Field(default=None, max_length=255)
    email_verification_sent_at: Optional[datetime] = Field(default=None)

    # Password reset
    password_reset_token: Optional[str] = Field(default=None, max_length=255)
    password_reset_sent_at: Optional[datetime] = Field(default=None)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    refresh_tokens: list["RefreshToken"] = Relationship(back_populates="user")


class RefreshToken(SQLModel, table=True):
    """Refresh token model for token rotation."""

    __tablename__ = "refresh_tokens"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    token: str = Field(unique=True, index=True, max_length=500)
    expires_at: datetime
    is_revoked: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="refresh_tokens")
```

### Database Indexes

```python
# Add these indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_oauth ON users(oauth_provider, oauth_id);
CREATE INDEX idx_refresh_tokens_user ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_token ON refresh_tokens(token);
CREATE INDEX idx_refresh_tokens_expires ON refresh_tokens(expires_at);
```

---

## Password Security

### Password Hashing with bcrypt

```python
# app/core/security.py
from passlib.context import CryptContext
from typing import Optional


# Create password context with bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password using bcrypt.

    Args:
        password: Plain text password

    Returns:
        Hashed password string
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash.

    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password from database

    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)
```

### Password Hashing with Argon2 (More Secure)

```python
# app/core/security.py
from passlib.context import CryptContext

# Argon2 is recommended for new applications (requires: pip install argon2-cffi)
pwd_context = CryptContext(
    schemes=["argon2", "bcrypt"],
    deprecated="auto",
    argon2__memory_cost=65536,  # 64 MB
    argon2__time_cost=3,         # 3 iterations
    argon2__parallelism=4,       # 4 parallel threads
)


def hash_password(password: str) -> str:
    """Hash a password using Argon2."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against Argon2 or bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)
```

### Password Validation

```python
# app/core/security.py
import re
from typing import Optional


class PasswordValidationError(Exception):
    """Custom exception for password validation errors."""
    pass


def validate_password(password: str) -> Optional[str]:
    """Validate password strength.

    Requirements:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character

    Args:
        password: Password to validate

    Returns:
        None if valid, error message if invalid
    """
    if len(password) < 8:
        return "Password must be at least 8 characters long"

    if not re.search(r"[A-Z]", password):
        return "Password must contain at least one uppercase letter"

    if not re.search(r"[a-z]", password):
        return "Password must contain at least one lowercase letter"

    if not re.search(r"\d", password):
        return "Password must contain at least one digit"

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return "Password must contain at least one special character"

    return None
```

---

## JWT Token Management

### JWT Token Creation & Validation

```python
# app/core/security.py
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from app.config import settings


def create_access_token(
    subject: str | UUID,
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[Dict[str, Any]] = None
) -> str:
    """Create a JWT access token.

    Args:
        subject: User ID or email (typically user ID)
        expires_delta: Custom expiration time (defaults to settings)
        additional_claims: Additional data to include in token

    Returns:
        Encoded JWT token string
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    }

    if additional_claims:
        to_encode.update(additional_claims)

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(subject: str | UUID) -> str:
    """Create a JWT refresh token (longer expiration).

    Args:
        subject: User ID

    Returns:
        Encoded JWT refresh token string
    """
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    }

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT token.

    Args:
        token: Encoded JWT token

    Returns:
        Token payload if valid, None if invalid or expired
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def verify_token_type(payload: Dict[str, Any], expected_type: str) -> bool:
    """Verify token type (access vs refresh).

    Args:
        payload: Decoded token payload
        expected_type: Expected token type ("access" or "refresh")

    Returns:
        True if token type matches, False otherwise
    """
    return payload.get("type") == expected_type
```

### Token Response Schema

```python
# app/schemas/auth.py
from pydantic import BaseModel


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # Seconds until access token expires


class TokenRefreshRequest(BaseModel):
    """Token refresh request schema."""
    refresh_token: str


class TokenRefreshResponse(BaseModel):
    """Token refresh response schema."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
```

---

## Authentication Endpoints

### User Registration

```python
# app/schemas/auth.py
from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    """User registration request schema."""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: Optional[str] = Field(None, max_length=255)


class UserResponse(BaseModel):
    """User response schema (public data only)."""
    id: UUID
    email: str
    full_name: Optional[str]
    is_active: bool
    is_verified: bool
    avatar_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
```

```python
# app/routers/auth.py
from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session, select
from app.core.database import get_session
from app.core.security import hash_password, validate_password
from app.models.user import User
from app.schemas.auth import UserRegisterRequest, UserResponse, TokenResponse
from app.services.auth_service import create_tokens_for_user
from uuid import uuid4


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegisterRequest,
    session: Session = Depends(get_session)
) -> TokenResponse:
    """Register a new user account.

    Validates email uniqueness, password strength, creates user with hashed password.
    Returns access and refresh tokens for immediate login.
    """
    # Check if email already exists
    existing_user = session.exec(
        select(User).where(User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Validate password strength
    password_error = validate_password(user_data.password)
    if password_error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=password_error
        )

    # Create new user
    user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        full_name=user_data.full_name,
        is_active=True,
        is_verified=False  # Require email verification
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    # Generate tokens
    tokens = create_tokens_for_user(user, session)

    return tokens
```

### User Login

```python
# app/schemas/auth.py
class UserLoginRequest(BaseModel):
    """User login request schema."""
    email: EmailStr
    password: str
```

```python
# app/routers/auth.py
from datetime import datetime, timedelta
from app.core.security import verify_password


# Account lockout settings
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15


@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: UserLoginRequest,
    session: Session = Depends(get_session)
) -> TokenResponse:
    """Authenticate user and return access tokens.

    Implements account lockout after failed attempts.
    """
    # Find user by email
    user = session.exec(
        select(User).where(User.email == credentials.email)
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Check if account is locked
    if user.locked_until and user.locked_until > datetime.utcnow():
        minutes_remaining = int((user.locked_until - datetime.utcnow()).total_seconds() / 60)
        raise HTTPException(
            status_code=status.HTTP_423_LOCKED,
            detail=f"Account locked due to multiple failed login attempts. Try again in {minutes_remaining} minutes."
        )

    # Verify password
    if not verify_password(credentials.password, user.hashed_password):
        # Increment failed attempts
        user.failed_login_attempts += 1

        if user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
            user.locked_until = datetime.utcnow() + timedelta(minutes=LOCKOUT_DURATION_MINUTES)
            session.add(user)
            session.commit()
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail=f"Account locked due to {MAX_FAILED_ATTEMPTS} failed login attempts. Try again in {LOCKOUT_DURATION_MINUTES} minutes."
            )

        session.add(user)
        session.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive. Please contact support."
        )

    # Reset failed attempts and update last login
    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login = datetime.utcnow()
    session.add(user)
    session.commit()

    # Generate tokens
    tokens = create_tokens_for_user(user, session)

    return tokens
```

### Token Refresh

```python
# app/routers/auth.py
@router.post("/refresh", response_model=TokenRefreshResponse)
async def refresh_token(
    request: TokenRefreshRequest,
    session: Session = Depends(get_session)
) -> TokenRefreshResponse:
    """Refresh access token using refresh token.

    Validates refresh token and issues new access token.
    """
    # Decode refresh token
    payload = decode_token(request.refresh_token)

    if not payload or not verify_token_type(payload, "refresh"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    # Check if refresh token exists and is not revoked
    refresh_token_record = session.exec(
        select(RefreshToken).where(
            RefreshToken.token == request.refresh_token,
            RefreshToken.is_revoked == False
        )
    ).first()

    if not refresh_token_record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found or revoked"
        )

    # Check if token is expired
    if refresh_token_record.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired"
        )

    # Get user
    user = session.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    # Create new access token
    access_token = create_access_token(subject=str(user.id))

    return TokenRefreshResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
```

### Logout

```python
# app/routers/auth.py
from app.dependencies.auth import get_current_user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: TokenRefreshRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> None:
    """Logout user by revoking refresh token.

    Client should delete stored tokens after this call.
    """
    # Revoke the refresh token
    refresh_token_record = session.exec(
        select(RefreshToken).where(
            RefreshToken.token == request.refresh_token,
            RefreshToken.user_id == current_user.id
        )
    ).first()

    if refresh_token_record:
        refresh_token_record.is_revoked = True
        session.add(refresh_token_record)
        session.commit()
```

### Logout from All Devices

```python
# app/routers/auth.py
@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
async def logout_all_devices(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> None:
    """Logout user from all devices by revoking all refresh tokens."""
    # Revoke all refresh tokens for this user
    refresh_tokens = session.exec(
        select(RefreshToken).where(
            RefreshToken.user_id == current_user.id,
            RefreshToken.is_revoked == False
        )
    ).all()

    for token in refresh_tokens:
        token.is_revoked = True
        session.add(token)

    session.commit()
```

---

## Authentication Dependencies

### get_current_user Dependency

```python
# app/dependencies/auth.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session
from app.core.database import get_session
from app.core.security import decode_token, verify_token_type
from app.models.user import User


# HTTP Bearer token scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    """Dependency to get current authenticated user from JWT token.

    Validates JWT token and returns User object.
    Use this dependency on protected endpoints.

    Example:
        @router.get("/protected")
        async def protected_route(user: User = Depends(get_current_user)):
            return {"message": f"Hello {user.email}"}

    Raises:
        HTTPException: 401 if token is invalid or user not found
    """
    token = credentials.credentials

    # Decode token
    payload = decode_token(token)

    if not payload or not verify_token_type(payload, "access"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user ID
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account"
        )

    return user
```

### Additional Auth Dependencies

```python
# app/dependencies/auth.py
async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Dependency to ensure user is active.

    Already checked in get_current_user, but useful for clarity.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


async def get_current_verified_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Dependency to ensure user has verified their email."""
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified. Please verify your email."
        )
    return current_user


async def get_current_superuser(
    current_user: User = Depends(get_current_user)
) -> User:
    """Dependency to ensure user is a superuser (admin)."""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user
```

### Using Auth Dependencies

```python
# app/routers/users.py
from fastapi import APIRouter, Depends
from app.dependencies.auth import (
    get_current_user,
    get_current_verified_user,
    get_current_superuser
)
from app.models.user import User


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me")
async def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    """Get current user's profile (requires authentication)."""
    return current_user


@router.post("/premium-feature")
async def use_premium_feature(
    current_user: User = Depends(get_current_verified_user)
):
    """Use premium feature (requires verified email)."""
    return {"message": f"Premium feature accessed by {current_user.email}"}


@router.get("/admin/users")
async def list_all_users(
    current_user: User = Depends(get_current_superuser),
    session: Session = Depends(get_session)
):
    """Admin endpoint to list all users (requires superuser)."""
    users = session.exec(select(User)).all()
    return users
```

---

## Frontend Setup (Next.js)

### Installation

```bash
# Create Next.js app with TypeScript
npx create-next-app@latest my-app --typescript --tailwind --app

cd my-app

# Install auth dependencies
npm install axios
npm install @tanstack/react-query  # For data fetching and caching
npm install zustand  # For state management
npm install js-cookie  # For cookie management
```

### Project Structure

```
frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx
│   ├── (auth)/
│   │   ├── login/
│   │   │   └── page.tsx
│   │   └── register/
│   │       └── page.tsx
│   ├── (protected)/
│   │   ├── layout.tsx          # Protected layout with auth check
│   │   ├── dashboard/
│   │   │   └── page.tsx
│   │   └── profile/
│   │       └── page.tsx
│   └── api/
│       └── auth/
│           └── [...nextauth]/
│               └── route.ts
├── components/
│   ├── auth/
│   │   ├── LoginForm.tsx
│   │   ├── RegisterForm.tsx
│   │   └── ProtectedRoute.tsx
│   └── ui/
├── lib/
│   ├── api/
│   │   ├── client.ts           # Axios instance
│   │   └── auth.ts             # Auth API calls
│   ├── stores/
│   │   └── auth.ts             # Auth state store
│   └── utils/
│       └── auth.ts             # Auth utilities
├── middleware.ts                # Route protection
└── .env.local
```

### Environment Variables (.env.local)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### API Client Setup

```typescript
// lib/api/client.ts
import axios from 'axios';
import Cookies from 'js-cookie';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

// Create axios instance
export const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true,  // Send cookies with requests
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = Cookies.get('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for token refresh
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If error is 401 and we haven't retried yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = Cookies.get('refresh_token');

        if (!refreshToken) {
          throw new Error('No refresh token');
        }

        // Attempt to refresh token
        const response = await axios.post(
          `${API_URL}/auth/refresh`,
          { refresh_token: refreshToken },
          { withCredentials: true }
        );

        const { access_token } = response.data;

        // Save new access token
        Cookies.set('access_token', access_token, {
          secure: process.env.NODE_ENV === 'production',
          sameSite: 'strict',
        });

        // Retry original request with new token
        originalRequest.headers.Authorization = `Bearer ${access_token}`;
        return apiClient(originalRequest);
      } catch (refreshError) {
        // Refresh failed, clear tokens and redirect to login
        Cookies.remove('access_token');
        Cookies.remove('refresh_token');

        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }

        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);
```

### Auth API Functions

```typescript
// lib/api/auth.ts
import { apiClient } from './client';
import Cookies from 'js-cookie';

export interface RegisterData {
  email: string;
  password: string;
  full_name?: string;
}

export interface LoginData {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface User {
  id: string;
  email: string;
  full_name?: string;
  is_active: boolean;
  is_verified: boolean;
  avatar_url?: string;
  created_at: string;
}

/**
 * Register a new user account
 */
export async function register(data: RegisterData): Promise<TokenResponse> {
  const response = await apiClient.post<TokenResponse>('/auth/register', data);

  // Save tokens to cookies
  saveTokens(response.data);

  return response.data;
}

/**
 * Login with email and password
 */
export async function login(data: LoginData): Promise<TokenResponse> {
  const response = await apiClient.post<TokenResponse>('/auth/login', data);

  // Save tokens to cookies
  saveTokens(response.data);

  return response.data;
}

/**
 * Logout current user
 */
export async function logout(): Promise<void> {
  const refreshToken = Cookies.get('refresh_token');

  if (refreshToken) {
    try {
      await apiClient.post('/auth/logout', {
        refresh_token: refreshToken,
      });
    } catch (error) {
      console.error('Logout error:', error);
    }
  }

  // Clear tokens
  clearTokens();
}

/**
 * Get current user profile
 */
export async function getCurrentUser(): Promise<User> {
  const response = await apiClient.get<User>('/users/me');
  return response.data;
}

/**
 * Refresh access token
 */
export async function refreshAccessToken(): Promise<TokenResponse> {
  const refreshToken = Cookies.get('refresh_token');

  if (!refreshToken) {
    throw new Error('No refresh token available');
  }

  const response = await apiClient.post<TokenResponse>('/auth/refresh', {
    refresh_token: refreshToken,
  });

  // Save new access token
  Cookies.set('access_token', response.data.access_token, {
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
  });

  return response.data;
}

/**
 * Save tokens to cookies
 */
function saveTokens(tokens: TokenResponse): void {
  const isProduction = process.env.NODE_ENV === 'production';

  Cookies.set('access_token', tokens.access_token, {
    expires: tokens.expires_in / 86400,  // Convert seconds to days
    secure: isProduction,
    sameSite: 'strict',
  });

  Cookies.set('refresh_token', tokens.refresh_token, {
    expires: 7,  // 7 days
    secure: isProduction,
    sameSite: 'strict',
  });
}

/**
 * Clear all auth tokens
 */
function clearTokens(): void {
  Cookies.remove('access_token');
  Cookies.remove('refresh_token');
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated(): boolean {
  return !!Cookies.get('access_token');
}
```

### Auth Store (Zustand)

```typescript
// lib/stores/auth.ts
import { create } from 'zustand';
import { User } from '../api/auth';
import { getCurrentUser, logout as apiLogout } from '../api/auth';

interface AuthState {
  user: User | null;
  isLoading: boolean;
  error: string | null;

  // Actions
  setUser: (user: User | null) => void;
  fetchUser: () => Promise<void>;
  logout: () => Promise<void>;
  clearError: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isLoading: false,
  error: null,

  setUser: (user) => set({ user }),

  fetchUser: async () => {
    set({ isLoading: true, error: null });
    try {
      const user = await getCurrentUser();
      set({ user, isLoading: false });
    } catch (error: any) {
      set({
        user: null,
        isLoading: false,
        error: error.response?.data?.detail || 'Failed to fetch user',
      });
    }
  },

  logout: async () => {
    try {
      await apiLogout();
      set({ user: null, error: null });
    } catch (error: any) {
      set({ error: error.response?.data?.detail || 'Logout failed' });
    }
  },

  clearError: () => set({ error: null }),
}));
```

---

## Session Management

### Token Storage Strategies

**Option 1: HTTP-Only Cookies (Most Secure)**

```typescript
// Backend: Set HTTP-only cookies
from fastapi import Response

@router.post("/login")
async def login(response: Response, credentials: UserLoginRequest):
    # ... authenticate user ...

    tokens = create_tokens_for_user(user, session)

    # Set HTTP-only cookies
    response.set_cookie(
        key="access_token",
        value=tokens.access_token,
        httponly=True,
        secure=True,  # HTTPS only
        samesite="strict",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )

    response.set_cookie(
        key="refresh_token",
        value=tokens.refresh_token,
        httponly=True,
        secure=True,
        samesite="strict",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
    )

    return {"message": "Login successful"}
```

```typescript
// Frontend: Read from cookies (automatically sent)
// No JavaScript access to tokens (more secure against XSS)
```

**Option 2: localStorage (Less Secure, but simpler)**

```typescript
// lib/utils/auth.ts
export function saveTokens(accessToken: string, refreshToken: string): void {
  localStorage.setItem('access_token', accessToken);
  localStorage.setItem('refresh_token', refreshToken);
}

export function getAccessToken(): string | null {
  return localStorage.getItem('access_token');
}

export function getRefreshToken(): string | null {
  return localStorage.getItem('refresh_token');
}

export function clearTokens(): void {
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
}
```

⚠️ **Security Note:** localStorage is vulnerable to XSS attacks. Use HTTP-only cookies in production.

### Session Persistence

```typescript
// lib/hooks/useAuth.ts
import { useEffect } from 'react';
import { useAuthStore } from '../stores/auth';
import { isAuthenticated } from '../api/auth';

export function useAuth() {
  const { user, fetchUser, logout } = useAuthStore();

  useEffect(() => {
    // Restore session on mount
    if (isAuthenticated() && !user) {
      fetchUser();
    }
  }, [user, fetchUser]);

  return { user, logout };
}
```

### Auth Context Provider

```typescript
// components/auth/AuthProvider.tsx
'use client';

import { createContext, useContext, useEffect, useState } from 'react';
import { User } from '@/lib/api/auth';
import { useAuthStore } from '@/lib/stores/auth';
import { isAuthenticated } from '@/lib/api/auth';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  isLoading: true,
  isAuthenticated: false,
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const { user, fetchUser } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function initAuth() {
      if (isAuthenticated()) {
        await fetchUser();
      }
      setIsLoading(false);
    }

    initAuth();
  }, [fetchUser]);

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated: !!user,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
```

```typescript
// app/layout.tsx
import { AuthProvider } from '@/components/auth/AuthProvider';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
```

---

## Authorization Patterns

### Role-Based Access Control (RBAC)

```python
# app/models/user.py
from enum import Enum

class UserRole(str, Enum):
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"

class User(SQLModel, table=True):
    # ... existing fields ...
    role: UserRole = Field(default=UserRole.USER)
```

```python
# app/dependencies/auth.py
from app.models.user import UserRole

def require_role(required_role: UserRole):
    """Dependency factory to require specific role."""
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_role_hierarchy = {
            UserRole.USER: 0,
            UserRole.MODERATOR: 1,
            UserRole.ADMIN: 2,
        }

        if user_role_hierarchy[current_user.role] < user_role_hierarchy[required_role]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires {required_role} role or higher"
            )

        return current_user

    return role_checker
```

```python
# Usage in routes
@router.delete("/users/{user_id}")
async def delete_user(
    user_id: UUID,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    session: Session = Depends(get_session)
):
    """Delete user (admin only)."""
    # ... implementation ...
```

### Permission-Based Authorization

```python
# app/models/permission.py
from sqlmodel import SQLModel, Field, Relationship

class Permission(SQLModel, table=True):
    """Permission model."""
    __tablename__ = "permissions"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(unique=True, index=True)  # "tasks:create", "tasks:delete"
    description: str

class UserPermission(SQLModel, table=True):
    """User-Permission junction table."""
    __tablename__ = "user_permissions"

    user_id: UUID = Field(foreign_key="users.id", primary_key=True)
    permission_id: UUID = Field(foreign_key="permissions.id", primary_key=True)
```

```python
# app/dependencies/auth.py
from sqlmodel import select
from app.models.permission import UserPermission, Permission

def require_permission(permission_name: str):
    """Dependency factory to require specific permission."""
    async def permission_checker(
        current_user: User = Depends(get_current_user),
        session: Session = Depends(get_session)
    ) -> User:
        # Check if user has permission
        has_permission = session.exec(
            select(UserPermission)
            .join(Permission)
            .where(
                UserPermission.user_id == current_user.id,
                Permission.name == permission_name
            )
        ).first()

        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission: {permission_name}"
            )

        return current_user

    return permission_checker
```

```python
# Usage
@router.post("/tasks")
async def create_task(
    task_data: TaskCreateRequest,
    user: User = Depends(require_permission("tasks:create")),
    session: Session = Depends(get_session)
):
    """Create task (requires tasks:create permission)."""
    # ... implementation ...
```

### Frontend Authorization

```typescript
// components/auth/ProtectedRoute.tsx
'use client';

import { useAuth } from './AuthProvider';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

interface ProtectedRouteProps {
  children: React.ReactNode;
  requireVerified?: boolean;
}

export function ProtectedRoute({
  children,
  requireVerified = false,
}: ProtectedRouteProps) {
  const { user, isLoading, isAuthenticated } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading) {
      if (!isAuthenticated) {
        router.push('/login');
      } else if (requireVerified && !user?.is_verified) {
        router.push('/verify-email');
      }
    }
  }, [isLoading, isAuthenticated, user, requireVerified, router]);

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (!isAuthenticated) {
    return null;
  }

  if (requireVerified && !user?.is_verified) {
    return null;
  }

  return <>{children}</>;
}
```

```typescript
// middleware.ts (Route protection at edge)
import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  const token = request.cookies.get('access_token');
  const isAuthPage = request.nextUrl.pathname.startsWith('/login') ||
                     request.nextUrl.pathname.startsWith('/register');
  const isProtectedPage = request.nextUrl.pathname.startsWith('/dashboard');

  // Redirect to login if accessing protected page without token
  if (isProtectedPage && !token) {
    return NextResponse.redirect(new URL('/login', request.url));
  }

  // Redirect to dashboard if accessing auth pages with token
  if (isAuthPage && token) {
    return NextResponse.redirect(new URL('/dashboard', request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ['/dashboard/:path*', '/login', '/register'],
};
```

---

## Security Best Practices

### 1. Secure Password Storage

```python
✅ DO: Use bcrypt or Argon2 with proper cost factors
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

❌ DON'T: Use weak hashing (MD5, SHA1) or store plain text
password = hashlib.md5(password.encode()).hexdigest()  # NEVER do this!
```

### 2. JWT Token Security

```python
✅ DO: Use strong secret keys and short expiration times
SECRET_KEY = secrets.token_urlsafe(32)  # Generate secure random key
ACCESS_TOKEN_EXPIRE_MINUTES = 15       # Short expiration

❌ DON'T: Use predictable secrets or long expirations
SECRET_KEY = "mysecret"  # NEVER use weak secrets!
ACCESS_TOKEN_EXPIRE_MINUTES = 43200  # 30 days is too long
```

### 3. HTTP-Only Cookies

```python
✅ DO: Use HTTP-only, secure, SameSite cookies
response.set_cookie(
    key="access_token",
    value=token,
    httponly=True,    # Not accessible via JavaScript
    secure=True,      # HTTPS only
    samesite="strict" # CSRF protection
)

❌ DON'T: Store tokens in localStorage accessible to JavaScript
localStorage.setItem("token", token)  # Vulnerable to XSS
```

### 4. CORS Configuration

```python
# app/main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,  # Specific origins only
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

❌ DON'T: Allow all origins
allow_origins=["*"]  # Security risk!
```

### 5. Rate Limiting

```python
# app/main.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply to auth endpoints
@router.post("/login")
@limiter.limit("5/minute")  # 5 attempts per minute
async def login(request: Request, ...):
    # ... implementation ...
```

### 6. Input Validation

```python
✅ DO: Validate all inputs with Pydantic
class UserRegisterRequest(BaseModel):
    email: EmailStr  # Validates email format
    password: str = Field(..., min_length=8, max_length=100)

❌ DON'T: Trust user input
user = User(email=request_data["email"])  # No validation
```

### 7. SQL Injection Prevention

```python
✅ DO: Use ORM queries
users = session.exec(select(User).where(User.email == email)).all()

❌ DON'T: Use string concatenation
session.exec(f"SELECT * FROM users WHERE email = '{email}'")  # SQL injection!
```

### 8. CSRF Protection

```typescript
// Frontend: Include CSRF token in requests
const csrfToken = document.cookie
  .split('; ')
  .find(row => row.startsWith('csrf_token='))
  ?.split('=')[1];

apiClient.defaults.headers.common['X-CSRF-Token'] = csrfToken;
```

```python
# Backend: Validate CSRF token
from fastapi_csrf_protect import CsrfProtect

@router.post("/protected")
async def protected_route(csrf_protect: CsrfProtect = Depends()):
    csrf_protect.validate_csrf(request)
    # ... implementation ...
```

---

## User Profile Management

### Get Current User Profile

```python
# app/routers/users.py
@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """Get current authenticated user's profile."""
    return current_user
```

### Update Profile

```python
# app/schemas/user.py
class UserUpdateRequest(BaseModel):
    """User profile update request."""
    full_name: Optional[str] = Field(None, max_length=255)
    avatar_url: Optional[str] = Field(None, max_length=500)
```

```python
# app/routers/users.py
@router.patch("/me", response_model=UserResponse)
async def update_profile(
    update_data: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> UserResponse:
    """Update current user's profile."""
    # Update only provided fields
    if update_data.full_name is not None:
        current_user.full_name = update_data.full_name

    if update_data.avatar_url is not None:
        current_user.avatar_url = update_data.avatar_url

    current_user.updated_at = datetime.utcnow()
    session.add(current_user)
    session.commit()
    session.refresh(current_user)

    return current_user
```

### Change Password

```python
# app/schemas/user.py
class ChangePasswordRequest(BaseModel):
    """Change password request."""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)
```

```python
# app/routers/users.py
@router.post("/me/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> None:
    """Change current user's password."""
    # Verify current password
    if not verify_password(password_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect current password"
        )

    # Validate new password
    password_error = validate_password(password_data.new_password)
    if password_error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=password_error
        )

    # Don't allow reusing same password
    if verify_password(password_data.new_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password"
        )

    # Update password
    current_user.hashed_password = hash_password(password_data.new_password)
    current_user.updated_at = datetime.utcnow()
    session.add(current_user)
    session.commit()

    # Optionally: Revoke all refresh tokens to logout from other devices
    # ... implementation ...
```

### Delete Account

```python
# app/routers/users.py
@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> None:
    """Delete current user's account (soft delete)."""
    # Soft delete (deactivate account)
    current_user.is_active = False
    current_user.updated_at = datetime.utcnow()
    session.add(current_user)

    # Revoke all refresh tokens
    refresh_tokens = session.exec(
        select(RefreshToken).where(RefreshToken.user_id == current_user.id)
    ).all()
    for token in refresh_tokens:
        token.is_revoked = True
        session.add(token)

    session.commit()
```

---

## Common Integration Patterns

### Complete Login Flow

```typescript
// app/(auth)/login/page.tsx
'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { login } from '@/lib/api/auth';
import { useAuthStore } from '@/lib/stores/auth';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const router = useRouter();
  const { fetchUser } = useAuthStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      await login({ email, password });
      await fetchUser();  // Load user data
      router.push('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center">
      <form onSubmit={handleSubmit} className="w-full max-w-md space-y-4">
        <h1 className="text-2xl font-bold">Login</h1>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            {error}
          </div>
        )}

        <div>
          <label className="block text-sm font-medium mb-1">Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className="w-full px-3 py-2 border rounded"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1">Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            className="w-full px-3 py-2 border rounded"
          />
        </div>

        <button
          type="submit"
          disabled={isLoading}
          className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50"
        >
          {isLoading ? 'Logging in...' : 'Login'}
        </button>
      </form>
    </div>
  );
}
```

### Protected Dashboard

```typescript
// app/(protected)/dashboard/page.tsx
'use client';

import { useAuth } from '@/components/auth/AuthProvider';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

export default function DashboardPage() {
  const { user, isLoading, isAuthenticated } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/login');
    }
  }, [isLoading, isAuthenticated, router]);

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (!user) {
    return null;
  }

  return (
    <div className="min-h-screen p-8">
      <h1 className="text-3xl font-bold mb-4">Dashboard</h1>
      <p>Welcome, {user.full_name || user.email}!</p>

      {!user.is_verified && (
        <div className="mt-4 bg-yellow-50 border border-yellow-200 p-4 rounded">
          Please verify your email address.
        </div>
      )}
    </div>
  );
}
```

### Protected API Route

```python
# app/routers/tasks.py
from fastapi import APIRouter, Depends
from app.dependencies.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.get("/")
async def get_user_tasks(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get tasks for current user (protected endpoint)."""
    tasks = session.exec(
        select(Task).where(Task.user_id == current_user.id)
    ).all()

    return tasks
```

---

## Error Handling

### Backend Error Responses

```python
# app/schemas/error.py
from pydantic import BaseModel

class ErrorDetail(BaseModel):
    """Error detail schema."""
    field: Optional[str] = None
    message: str

class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str
    errors: Optional[list[ErrorDetail]] = None
```

```python
# app/main.py
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with detailed field errors."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"] if loc != "body"),
            "message": error["msg"]
        })

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": errors
        }
    )
```

### Frontend Error Handling

```typescript
// lib/utils/errors.ts
export interface ApiError {
  detail: string;
  errors?: Array<{
    field: string;
    message: string;
  }>;
}

export function getErrorMessage(error: any): string {
  if (error.response?.data?.detail) {
    return error.response.data.detail;
  }

  if (error.message) {
    return error.message;
  }

  return 'An unexpected error occurred';
}

export function getFieldErrors(error: any): Record<string, string> {
  const fieldErrors: Record<string, string> = {};

  if (error.response?.data?.errors) {
    error.response.data.errors.forEach((err: any) => {
      if (err.field) {
        fieldErrors[err.field] = err.message;
      }
    });
  }

  return fieldErrors;
}
```

```typescript
// components/auth/RegisterForm.tsx
const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

const handleSubmit = async (e: React.FormEvent) => {
  e.preventDefault();
  setError('');
  setFieldErrors({});

  try {
    await register({ email, password, full_name });
    router.push('/dashboard');
  } catch (err: any) {
    setError(getErrorMessage(err));
    setFieldErrors(getFieldErrors(err));
  }
};

// In form
<input
  type="email"
  value={email}
  onChange={(e) => setEmail(e.target.value)}
  className={fieldErrors.email ? 'border-red-500' : ''}
/>
{fieldErrors.email && (
  <p className="text-red-500 text-sm mt-1">{fieldErrors.email}</p>
)}
```

---

## OAuth Integration

### Google OAuth (Backend)

```python
# Install: pip install authlib httpx

# app/routers/auth.py
from authlib.integrations.starlette_client import OAuth
from starlette.config import Config
from fastapi import Request

config = Config('.env')
oauth = OAuth(config)

oauth.register(
    name='google',
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

@router.get("/oauth/google")
async def google_login(request: Request):
    """Initiate Google OAuth flow."""
    redirect_uri = request.url_for('google_callback')
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/oauth/google/callback")
async def google_callback(
    request: Request,
    session: Session = Depends(get_session)
):
    """Handle Google OAuth callback."""
    try:
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get('userinfo')

        if not user_info:
            raise HTTPException(status_code=400, detail="Failed to get user info")

        # Find or create user
        user = session.exec(
            select(User).where(
                User.oauth_provider == "google",
                User.oauth_id == user_info['sub']
            )
        ).first()

        if not user:
            # Check if email already exists
            existing_user = session.exec(
                select(User).where(User.email == user_info['email'])
            ).first()

            if existing_user:
                raise HTTPException(
                    status_code=409,
                    detail="Email already registered with different provider"
                )

            # Create new user
            user = User(
                email=user_info['email'],
                full_name=user_info.get('name'),
                avatar_url=user_info.get('picture'),
                oauth_provider="google",
                oauth_id=user_info['sub'],
                is_verified=True,  # Google emails are verified
                hashed_password=hash_password(secrets.token_urlsafe(32))  # Random password
            )
            session.add(user)
            session.commit()
            session.refresh(user)

        # Generate tokens
        tokens = create_tokens_for_user(user, session)

        # Redirect to frontend with tokens
        frontend_url = f"{settings.FRONTEND_URL}/auth/callback"
        return RedirectResponse(
            url=f"{frontend_url}?access_token={tokens.access_token}&refresh_token={tokens.refresh_token}"
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
```

### Google OAuth (Frontend)

```typescript
// app/(auth)/login/page.tsx
const handleGoogleLogin = () => {
  window.location.href = `${process.env.NEXT_PUBLIC_API_URL}/auth/oauth/google`;
};

<button
  onClick={handleGoogleLogin}
  className="w-full bg-white border py-2 rounded flex items-center justify-center"
>
  <svg className="w-5 h-5 mr-2" viewBox="0 0 24 24">
    {/* Google icon */}
  </svg>
  Continue with Google
</button>
```

```typescript
// app/auth/callback/page.tsx
'use client';

import { useEffect } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import Cookies from 'js-cookie';

export default function AuthCallbackPage() {
  const router = useRouter();
  const searchParams = useSearchParams();

  useEffect(() => {
    const accessToken = searchParams.get('access_token');
    const refreshToken = searchParams.get('refresh_token');

    if (accessToken && refreshToken) {
      // Save tokens
      Cookies.set('access_token', accessToken, {
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'strict',
      });

      Cookies.set('refresh_token', refreshToken, {
        expires: 7,
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'strict',
      });

      // Redirect to dashboard
      router.push('/dashboard');
    } else {
      router.push('/login?error=oauth_failed');
    }
  }, [searchParams, router]);

  return <div>Processing login...</div>;
}
```

---

## Common Pitfalls to Avoid

### 1. Storing Sensitive Data in JWT

```python
❌ DON'T: Store sensitive data in JWT tokens
token_data = {
    "sub": str(user.id),
    "password": user.hashed_password,  # NEVER include passwords!
    "ssn": user.ssn,  # NEVER include sensitive PII!
}

✅ DO: Store only user ID and minimal claims
token_data = {
    "sub": str(user.id),
    "type": "access"
}
```

### 2. Not Validating Token Type

```python
❌ DON'T: Accept any token type
payload = decode_token(token)
user_id = payload.get("sub")  # Could be refresh token!

✅ DO: Validate token type
payload = decode_token(token)
if not verify_token_type(payload, "access"):
    raise HTTPException(401, "Invalid token type")
```

### 3. Long Access Token Expiration

```python
❌ DON'T: Use long expiration for access tokens
ACCESS_TOKEN_EXPIRE_MINUTES = 43200  # 30 days

✅ DO: Use short expiration with refresh tokens
ACCESS_TOKEN_EXPIRE_MINUTES = 15  # 15 minutes
REFRESH_TOKEN_EXPIRE_DAYS = 7     # 7 days
```

### 4. No Rate Limiting on Auth Endpoints

```python
❌ DON'T: Allow unlimited login attempts
@router.post("/login")
async def login(...):
    # No rate limiting

✅ DO: Implement rate limiting
@router.post("/login")
@limiter.limit("5/minute")
async def login(request: Request, ...):
    # Protected from brute force
```

### 5. Ignoring CORS in Production

```python
❌ DON'T: Allow all origins
allow_origins=["*"]

✅ DO: Specify allowed origins
allow_origins=["https://myapp.com", "https://www.myapp.com"]
```

### 6. Not Revoking Tokens on Logout

```python
❌ DON'T: Just delete tokens client-side
# Client deletes tokens, but they're still valid

✅ DO: Maintain token blacklist or use refresh token rotation
# Revoke refresh token in database
refresh_token.is_revoked = True
```

### 7. Weak Password Requirements

```python
❌ DON'T: Accept weak passwords
password: str  # No validation

✅ DO: Enforce strong password policy
password: str = Field(..., min_length=8)
# + validation for uppercase, lowercase, digits, special chars
```

### 8. Missing Account Lockout

```python
❌ DON'T: Allow unlimited failed login attempts
if not verify_password(password, user.hashed_password):
    raise HTTPException(401, "Invalid credentials")

✅ DO: Implement account lockout
user.failed_attempts += 1
if user.failed_attempts >= 5:
    user.locked_until = datetime.utcnow() + timedelta(minutes=15)
```

---

## Decision Trees

### Token Storage Decision

```
Where to store tokens?
├─ Maximum security needed?
│  ├─ Yes → HTTP-only cookies (backend sets cookies)
│  │        + CSRF protection required
│  │        + Works with SSR
│  └─ No → Continue to next question
├─ Using SSR (Server-Side Rendering)?
│  ├─ Yes → HTTP-only cookies (easier SSR access)
│  └─ No → Continue to next question
├─ Simple SPA with no SSR?
│  ├─ Yes → localStorage or sessionStorage
│  │        - Vulnerable to XSS
│  │        + Simple implementation
│  └─ No → HTTP-only cookies (default choice)
```

### Authentication Flow Decision

```
Which authentication flow?
├─ Internal users only?
│  ├─ Yes → Email/Password authentication
│  └─ No → Continue to next question
├─ Consumer-facing app?
│  ├─ Yes → Email/Password + OAuth (Google, GitHub)
│  │        + Better UX
│  │        + Lower friction
│  └─ No → Continue to next question
├─ Enterprise users?
│  └─ Yes → SAML/SSO integration
             + Organization management
```

### Session Management Decision

```
How to manage sessions?
├─ Stateless authentication needed?
│  ├─ Yes → JWT tokens only
│  │        + No server-side storage
│  │        - Cannot revoke tokens easily
│  └─ No → Continue to next question
├─ Need instant revocation?
│  ├─ Yes → Database-backed sessions
│  │        + Can revoke immediately
│  │        - Requires database queries
│  └─ No → JWT with refresh token rotation
             + Balanced approach
             + Refresh tokens in database
```

---

## Complete Examples

### Example 1: Complete Registration Flow

**Backend:**

```python
# app/routers/auth.py
from app.services.email_service import send_verification_email
import secrets

@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(
    user_data: UserRegisterRequest,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session)
):
    """Register new user with email verification."""
    # Check existing user
    existing = session.exec(
        select(User).where(User.email == user_data.email)
    ).first()

    if existing:
        raise HTTPException(409, "Email already registered")

    # Validate password
    if error := validate_password(user_data.password):
        raise HTTPException(422, error)

    # Create user
    verification_token = secrets.token_urlsafe(32)
    user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        full_name=user_data.full_name,
        is_verified=False,
        email_verification_token=verification_token,
        email_verification_sent_at=datetime.utcnow()
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    # Send verification email (background task)
    background_tasks.add_task(
        send_verification_email,
        email=user.email,
        token=verification_token
    )

    # Return tokens
    return create_tokens_for_user(user, session)


@router.post("/verify-email")
async def verify_email(
    token: str,
    session: Session = Depends(get_session)
):
    """Verify user email with token."""
    user = session.exec(
        select(User).where(User.email_verification_token == token)
    ).first()

    if not user:
        raise HTTPException(400, "Invalid verification token")

    # Check token expiration (24 hours)
    if user.email_verification_sent_at:
        expiry = user.email_verification_sent_at + timedelta(days=1)
        if datetime.utcnow() > expiry:
            raise HTTPException(400, "Verification token expired")

    # Verify user
    user.is_verified = True
    user.email_verification_token = None
    user.email_verification_sent_at = None
    session.add(user)
    session.commit()

    return {"message": "Email verified successfully"}
```

**Frontend:**

```typescript
// app/(auth)/register/page.tsx
'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { register } from '@/lib/api/auth';
import { getErrorMessage, getFieldErrors } from '@/lib/utils/errors';

export default function RegisterPage() {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    full_name: '',
  });
  const [error, setError] = useState('');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [isLoading, setIsLoading] = useState(false);
  const router = useRouter();

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData(prev => ({
      ...prev,
      [e.target.name]: e.target.value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setFieldErrors({});

    // Client-side validation
    if (formData.password !== formData.confirmPassword) {
      setFieldErrors({ confirmPassword: 'Passwords do not match' });
      return;
    }

    setIsLoading(true);

    try {
      await register({
        email: formData.email,
        password: formData.password,
        full_name: formData.full_name || undefined,
      });

      router.push('/verify-email-sent');
    } catch (err: any) {
      setError(getErrorMessage(err));
      setFieldErrors(getFieldErrors(err));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <form onSubmit={handleSubmit} className="w-full max-w-md bg-white p-8 rounded-lg shadow">
        <h1 className="text-2xl font-bold mb-6">Create Account</h1>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        <div className="mb-4">
          <label className="block text-sm font-medium mb-1">
            Full Name
          </label>
          <input
            type="text"
            name="full_name"
            value={formData.full_name}
            onChange={handleChange}
            className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div className="mb-4">
          <label className="block text-sm font-medium mb-1">
            Email <span className="text-red-500">*</span>
          </label>
          <input
            type="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
            required
            className={`w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500 ${
              fieldErrors.email ? 'border-red-500' : ''
            }`}
          />
          {fieldErrors.email && (
            <p className="text-red-500 text-sm mt-1">{fieldErrors.email}</p>
          )}
        </div>

        <div className="mb-4">
          <label className="block text-sm font-medium mb-1">
            Password <span className="text-red-500">*</span>
          </label>
          <input
            type="password"
            name="password"
            value={formData.password}
            onChange={handleChange}
            required
            minLength={8}
            className={`w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500 ${
              fieldErrors.password ? 'border-red-500' : ''
            }`}
          />
          {fieldErrors.password && (
            <p className="text-red-500 text-sm mt-1">{fieldErrors.password}</p>
          )}
          <p className="text-gray-500 text-xs mt-1">
            Must be at least 8 characters with uppercase, lowercase, number, and special character
          </p>
        </div>

        <div className="mb-6">
          <label className="block text-sm font-medium mb-1">
            Confirm Password <span className="text-red-500">*</span>
          </label>
          <input
            type="password"
            name="confirmPassword"
            value={formData.confirmPassword}
            onChange={handleChange}
            required
            className={`w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500 ${
              fieldErrors.confirmPassword ? 'border-red-500' : ''
            }`}
          />
          {fieldErrors.confirmPassword && (
            <p className="text-red-500 text-sm mt-1">{fieldErrors.confirmPassword}</p>
          )}
        </div>

        <button
          type="submit"
          disabled={isLoading}
          className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? 'Creating account...' : 'Sign Up'}
        </button>

        <p className="text-center text-sm text-gray-600 mt-4">
          Already have an account?{' '}
          <a href="/login" className="text-blue-600 hover:underline">
            Log in
          </a>
        </p>
      </form>
    </div>
  );
}
```

### Example 2: Password Reset Flow

**Backend:**

```python
# app/schemas/auth.py
class PasswordResetRequest(BaseModel):
    """Password reset request schema."""
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    """Password reset confirmation schema."""
    token: str
    new_password: str = Field(..., min_length=8, max_length=100)
```

```python
# app/routers/auth.py
@router.post("/password-reset/request", status_code=202)
async def request_password_reset(
    request_data: PasswordResetRequest,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session)
):
    """Request password reset email."""
    user = session.exec(
        select(User).where(User.email == request_data.email)
    ).first()

    # Always return success to prevent email enumeration
    if user:
        # Generate reset token
        reset_token = secrets.token_urlsafe(32)
        user.password_reset_token = reset_token
        user.password_reset_sent_at = datetime.utcnow()
        session.add(user)
        session.commit()

        # Send reset email (background task)
        background_tasks.add_task(
            send_password_reset_email,
            email=user.email,
            token=reset_token
        )

    return {"message": "If the email exists, a password reset link has been sent"}


@router.post("/password-reset/confirm", status_code=200)
async def confirm_password_reset(
    reset_data: PasswordResetConfirm,
    session: Session = Depends(get_session)
):
    """Confirm password reset with token."""
    user = session.exec(
        select(User).where(User.password_reset_token == reset_data.token)
    ).first()

    if not user:
        raise HTTPException(400, "Invalid reset token")

    # Check token expiration (1 hour)
    if user.password_reset_sent_at:
        expiry = user.password_reset_sent_at + timedelta(hours=1)
        if datetime.utcnow() > expiry:
            raise HTTPException(400, "Reset token expired")

    # Validate new password
    if error := validate_password(reset_data.new_password):
        raise HTTPException(422, error)

    # Update password
    user.hashed_password = hash_password(reset_data.new_password)
    user.password_reset_token = None
    user.password_reset_sent_at = None
    user.failed_login_attempts = 0
    user.locked_until = None
    session.add(user)

    # Revoke all refresh tokens (logout from all devices)
    tokens = session.exec(
        select(RefreshToken).where(
            RefreshToken.user_id == user.id,
            RefreshToken.is_revoked == False
        )
    ).all()
    for token in tokens:
        token.is_revoked = True
        session.add(token)

    session.commit()

    return {"message": "Password reset successful"}
```

**Frontend:**

```typescript
// app/(auth)/reset-password/page.tsx
'use client';

import { useState } from 'react';
import { apiClient } from '@/lib/api/client';

export default function ResetPasswordPage() {
  const [email, setEmail] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      await apiClient.post('/auth/password-reset/request', { email });
      setSubmitted(true);
    } catch (err: any) {
      setError('Failed to send reset email. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  if (submitted) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="max-w-md text-center">
          <h1 className="text-2xl font-bold mb-4">Check Your Email</h1>
          <p className="text-gray-600">
            If an account exists with {email}, you will receive a password reset link shortly.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center">
      <form onSubmit={handleSubmit} className="w-full max-w-md">
        <h1 className="text-2xl font-bold mb-4">Reset Password</h1>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        <div className="mb-4">
          <label className="block text-sm font-medium mb-1">Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className="w-full px-3 py-2 border rounded"
          />
        </div>

        <button
          type="submit"
          disabled={isLoading}
          className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50"
        >
          {isLoading ? 'Sending...' : 'Send Reset Link'}
        </button>
      </form>
    </div>
  );
}
```

---

## Summary

This guide covered comprehensive Better Auth implementation for FastAPI + Next.js applications:

**Backend (FastAPI):**
- ✅ User model with authentication fields
- ✅ Secure password hashing (bcrypt/Argon2)
- ✅ JWT token generation and validation
- ✅ Authentication dependencies and protected routes
- ✅ Registration, login, logout, token refresh
- ✅ Password reset and email verification
- ✅ Account lockout and rate limiting

**Frontend (Next.js):**
- ✅ Auth context provider and state management
- ✅ Login/register forms with validation
- ✅ Protected routes and middleware
- ✅ Automatic token refresh
- ✅ Error handling and user feedback

**Security:**
- ✅ HTTP-only cookies for token storage
- ✅ CSRF protection
- ✅ Rate limiting on auth endpoints
- ✅ Strong password requirements
- ✅ SQL injection prevention
- ✅ CORS configuration

**Best Practices:**
- ✅ Role-based and permission-based authorization
- ✅ Refresh token rotation
- ✅ Account lockout after failed attempts
- ✅ Audit logging
- ✅ Comprehensive error handling

Use this guide as a reference for implementing production-ready authentication in your full-stack applications.
