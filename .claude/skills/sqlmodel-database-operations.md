# SQLModel Database Operations & Modeling Guide

A comprehensive reference for database modeling and operations using SQLModel with SQLAlchemy in FastAPI applications, covering schema design, relationships, querying patterns, and performance optimization.

---

## Table of Contents

1. [Introduction to SQLModel](#introduction-to-sqlmodel)
2. [Model Definition](#model-definition)
3. [Field Types & Constraints](#field-types--constraints)
4. [Relationships](#relationships)
5. [Session Management](#session-management)
6. [Querying Patterns](#querying-patterns)
7. [Performance Optimization](#performance-optimization)
8. [Common Model Patterns](#common-model-patterns)
9. [Migration Strategies](#migration-strategies)
10. [Testing Database Code](#testing-database-code)
11. [Common Pitfalls to Avoid](#common-pitfalls-to-avoid)
12. [Decision Trees](#decision-trees)
13. [Complete Examples](#complete-examples)

---

## Introduction to SQLModel

### What is SQLModel?

SQLModel is a library that combines SQLAlchemy and Pydantic, allowing you to define database models that work as both:
- **Pydantic models** for data validation and API schemas
- **SQLAlchemy models** for database ORM operations

**Key Benefits:**
- Single source of truth for data models
- Automatic validation with Pydantic
- Type safety with full IDE support
- Async support for high-performance applications
- Seamless FastAPI integration

### Installation

```bash
# With UV (recommended)
uv pip install sqlmodel

# Or with pip
pip install sqlmodel

# For async support (PostgreSQL)
uv pip install sqlmodel asyncpg

# For SQLite async
uv pip install sqlmodel aiosqlite
```

### Basic Setup

```python
from sqlmodel import SQLModel, create_engine

# Sync engine
engine = create_engine("sqlite:///database.db", echo=True)

# Async engine (PostgreSQL)
from sqlmodel.ext.asyncio.session import AsyncEngine
from sqlalchemy.ext.asyncio import create_async_engine

async_engine = create_async_engine(
    "postgresql+asyncpg://user:password@localhost/dbname",
    echo=True,
    future=True
)
```

---

## Model Definition

### Creating SQLModel Classes

SQLModel classes inherit from `SQLModel` and use the `table=True` parameter to indicate they map to database tables.

**Basic Model:**
```python
from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime

class User(SQLModel, table=True):
    """User model - maps to 'user' table by default."""

    # Primary key with auto-increment
    id: Optional[int] = Field(default=None, primary_key=True)

    # Required fields
    email: str = Field(unique=True, index=True, max_length=255)
    username: str = Field(unique=True, index=True, max_length=50)

    # Optional fields with defaults
    full_name: Optional[str] = Field(default=None, max_length=100)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
```

### Table Configuration

**Custom Table Name:**
```python
class StudySession(SQLModel, table=True):
    __tablename__ = "study_sessions"  # Explicit table name

    id: Optional[int] = Field(default=None, primary_key=True)
    # ... other fields
```

**Table Arguments (Indexes, Constraints):**
```python
from sqlalchemy import Index, UniqueConstraint

class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    __table_args__ = (
        # Composite unique constraint
        UniqueConstraint("user_id", "title", name="uq_user_task_title"),
        # Composite index for common query
        Index("ix_task_user_status", "user_id", "status"),
        # Partial index (PostgreSQL)
        Index(
            "ix_active_tasks",
            "user_id",
            postgresql_where="status != 'completed'"
        ),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    title: str = Field(max_length=200)
    status: str = Field(default="pending", max_length=20)
```

### Separate Table and API Models

**Best Practice:** Separate table models from API schemas to avoid exposing sensitive fields.

```python
# Base model with common fields
class UserBase(SQLModel):
    email: str = Field(unique=True, max_length=255)
    username: str = Field(max_length=50)
    full_name: Optional[str] = None

# Table model with password hash
class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str  # Never exposed in API
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

# API schema for creating user (accepts password)
class UserCreate(UserBase):
    password: str = Field(min_length=8)

# API schema for responses (no password)
class UserRead(UserBase):
    id: int
    is_active: bool
    created_at: datetime

# API schema for updates (all fields optional)
class UserUpdate(SQLModel):
    email: Optional[str] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    password: Optional[str] = Field(default=None, min_length=8)
```

---

## Field Types & Constraints

### Common Field Types

```python
from typing import Optional
from datetime import datetime, date, time
from decimal import Decimal
from sqlmodel import Field, Column
from sqlalchemy import String, Text, JSON

class Product(SQLModel, table=True):
    # Integer types
    id: Optional[int] = Field(default=None, primary_key=True)
    quantity: int = Field(default=0, ge=0)  # >= 0

    # String types
    name: str = Field(max_length=100)  # VARCHAR(100)
    description: Optional[str] = Field(
        default=None,
        sa_column=Column(Text)  # TEXT column for long content
    )

    # Decimal for money (precise)
    price: Decimal = Field(max_digits=10, decimal_places=2)

    # Boolean
    is_available: bool = Field(default=True)

    # Date/Time types
    created_at: datetime = Field(default_factory=datetime.utcnow)
    publish_date: Optional[date] = None
    open_time: Optional[time] = None

    # JSON field (PostgreSQL, SQLite 3.38+)
    metadata: Optional[dict] = Field(
        default=None,
        sa_column=Column(JSON)
    )

    # Enum-like with validation
    status: str = Field(
        default="draft",
        max_length=20,
        regex="^(draft|published|archived)$"
    )
```

### Field Constraints

```python
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # String constraints
    email: str = Field(
        unique=True,           # UNIQUE constraint
        index=True,            # Create index
        max_length=255,        # VARCHAR(255)
        regex=r"^[^@]+@[^@]+\.[^@]+$"  # Email pattern
    )

    # Numeric constraints
    age: int = Field(ge=0, le=150)  # 0 <= age <= 150
    rating: float = Field(ge=0.0, le=5.0)

    # Required vs Optional
    username: str  # Required (NOT NULL)
    bio: Optional[str] = None  # Optional (NULL allowed)

    # Default values
    is_verified: bool = Field(default=False)
    join_date: datetime = Field(default_factory=datetime.utcnow)

    # Auto-generated values
    uuid: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        unique=True
    )
```

### Indexes

**Single Column Index:**
```python
email: str = Field(unique=True, index=True)
```

**Composite Index:**
```python
class Task(SQLModel, table=True):
    __table_args__ = (
        Index("ix_user_status", "user_id", "status"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    status: str
```

**Unique Composite Index:**
```python
class Enrollment(SQLModel, table=True):
    __table_args__ = (
        Index("ix_unique_enrollment", "user_id", "course_id", unique=True),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    course_id: int = Field(foreign_key="course.id")
```

**Partial Index (PostgreSQL):**
```python
from sqlalchemy import Index

class Order(SQLModel, table=True):
    __table_args__ = (
        # Index only pending orders for faster lookups
        Index(
            "ix_pending_orders",
            "user_id",
            postgresql_where="status = 'pending'"
        ),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int
    status: str
```

---

## Relationships

### One-to-Many Relationships

**Pattern:** One user has many tasks.

```python
from typing import Optional, List
from sqlmodel import Field, Relationship

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True)

    # Relationship - not a column, populated by ORM
    tasks: List["Task"] = Relationship(back_populates="user")

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str

    # Foreign key column
    user_id: int = Field(foreign_key="user.id", index=True)

    # Relationship to user
    user: Optional[User] = Relationship(back_populates="tasks")
```

**Usage:**
```python
# Access related objects
user = session.get(User, 1)
print(f"{user.username} has {len(user.tasks)} tasks")

for task in user.tasks:
    print(f"  - {task.title}")

# Access parent from child
task = session.get(Task, 1)
print(f"Task owner: {task.user.username}")
```

### Many-to-Many Relationships

**Pattern:** Users can enroll in many courses, courses have many students.

```python
# Association table (link table)
class UserCourseLink(SQLModel, table=True):
    __tablename__ = "user_course_link"

    user_id: int = Field(foreign_key="user.id", primary_key=True)
    course_id: int = Field(foreign_key="course.id", primary_key=True)

    # Optional: additional fields
    enrolled_at: datetime = Field(default_factory=datetime.utcnow)
    progress: float = Field(default=0.0)

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str

    # Many-to-many through link table
    courses: List["Course"] = Relationship(
        back_populates="students",
        link_model=UserCourseLink
    )

class Course(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str

    students: List[User] = Relationship(
        back_populates="courses",
        link_model=UserCourseLink
    )
```

**Usage:**
```python
# Add student to course
user = session.get(User, 1)
course = session.get(Course, 10)

user.courses.append(course)
session.commit()

# Query students in a course
course = session.get(Course, 10)
for student in course.students:
    print(student.username)
```

### One-to-One Relationships

**Pattern:** Each user has one profile.

```python
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str

    # One-to-one relationship
    profile: Optional["UserProfile"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"uselist": False}  # Returns single object
    )

class UserProfile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # Foreign key with unique constraint = one-to-one
    user_id: int = Field(foreign_key="user.id", unique=True, index=True)

    bio: Optional[str] = None
    avatar_url: Optional[str] = None

    user: Optional[User] = Relationship(back_populates="profile")
```

### Cascade Operations

**Delete Cascade:** When user is deleted, delete all their tasks.

```python
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str

    tasks: List["Task"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    user_id: int = Field(foreign_key="user.id", ondelete="CASCADE")

    user: Optional[User] = Relationship(back_populates="tasks")
```

**Cascade Options:**
- `all` - All cascades
- `delete` - Delete child when parent is deleted
- `delete-orphan` - Delete child when removed from relationship
- `save-update` - Add child to session when parent is added
- `merge` - Merge child when parent is merged
- `expunge` - Remove child from session when parent is removed
- `refresh-expire` - Refresh child when parent is refreshed

### Relationship Loading Strategies

```python
from sqlmodel import Relationship
from sqlalchemy.orm import selectinload, joinedload

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # Lazy loading (default) - query when accessed
    tasks: List["Task"] = Relationship(back_populates="user")

    # Eager loading with selectinload
    tasks_eager: List["Task"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"lazy": "selectin"}
    )

    # Joined loading - single query with JOIN
    tasks_joined: List["Task"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"lazy": "joined"}
    )
```

**Loading at Query Time:**
```python
from sqlmodel import select
from sqlalchemy.orm import selectinload, joinedload

# Eager load with selectinload (2 queries total)
statement = select(User).options(selectinload(User.tasks))
users = session.exec(statement).all()

# Eager load with joinedload (1 query with JOIN)
statement = select(User).options(joinedload(User.tasks))
users = session.exec(statement).all()

# Load multiple relationships
statement = (
    select(User)
    .options(selectinload(User.tasks))
    .options(selectinload(User.profile))
)
```

---

## Session Management

### Async Session Setup

```python
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession, AsyncEngine
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator

# Create async engine
DATABASE_URL = "postgresql+asyncpg://user:password@localhost/dbname"

async_engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=True,  # Log SQL queries
    future=True,
    pool_pre_ping=True,  # Verify connections before using
    pool_size=10,  # Connection pool size
    max_overflow=20  # Max connections beyond pool_size
)

# Create async session factory
async_session_maker = sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False  # Don't expire objects after commit
)

# Dependency for FastAPI
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

# Create tables
async def create_db_and_tables():
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
```

### Using Sessions in FastAPI

```python
from fastapi import FastAPI, Depends
from sqlmodel.ext.asyncio.session import AsyncSession

app = FastAPI()

@app.on_event("startup")
async def on_startup():
    await create_db_and_tables()

@app.post("/users/", response_model=UserRead)
async def create_user(
    user: UserCreate,
    session: AsyncSession = Depends(get_session)
):
    # Hash password
    hashed_password = hash_password(user.password)

    # Create user
    db_user = User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        hashed_password=hashed_password
    )

    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)  # Get generated ID

    return db_user
```

### Transaction Management

```python
async def transfer_credits(
    from_user_id: int,
    to_user_id: int,
    amount: int,
    session: AsyncSession
):
    """Transfer credits between users with transaction safety."""

    try:
        # Start transaction (implicit with session)
        from_user = await session.get(User, from_user_id)
        to_user = await session.get(User, to_user_id)

        if from_user.credits < amount:
            raise ValueError("Insufficient credits")

        # Update balances
        from_user.credits -= amount
        to_user.credits += amount

        # Create transaction record
        transaction = Transaction(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            amount=amount
        )
        session.add(transaction)

        # Commit all changes atomically
        await session.commit()

        return transaction

    except Exception as e:
        # Rollback on any error
        await session.rollback()
        raise
```

### Nested Transactions (Savepoints)

```python
async def complex_operation(session: AsyncSession):
    # Outer transaction
    user = User(username="john")
    session.add(user)

    # Savepoint
    async with session.begin_nested():
        # This can be rolled back independently
        profile = UserProfile(user_id=user.id, bio="Bio")
        session.add(profile)

        if some_condition:
            # Rollback just this savepoint
            await session.rollback()

    # Outer transaction continues
    await session.commit()
```

---

## Querying Patterns

### Basic CRUD Operations

**Create:**
```python
from sqlmodel import Session

# Create single record
async def create_user(session: AsyncSession, user: UserCreate):
    db_user = User(**user.model_dump(), hashed_password=hash_password(user.password))
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    return db_user

# Create multiple records
async def create_users_bulk(session: AsyncSession, users: List[UserCreate]):
    db_users = [User(**user.model_dump()) for user in users]
    session.add_all(db_users)
    await session.commit()
    return db_users
```

**Read:**
```python
from sqlmodel import select

# Get by primary key
async def get_user(session: AsyncSession, user_id: int):
    user = await session.get(User, user_id)
    return user

# Get one by condition
async def get_user_by_email(session: AsyncSession, email: str):
    statement = select(User).where(User.email == email)
    result = await session.exec(statement)
    user = result.first()
    return user

# Get all
async def get_users(session: AsyncSession):
    statement = select(User)
    result = await session.exec(statement)
    users = result.all()
    return users

# Get with limit and offset (pagination)
async def get_users_paginated(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 100
):
    statement = select(User).offset(skip).limit(limit)
    result = await session.exec(statement)
    return result.all()
```

**Update:**
```python
# Update single field
async def update_user_email(
    session: AsyncSession,
    user_id: int,
    new_email: str
):
    user = await session.get(User, user_id)
    if user:
        user.email = new_email
        user.updated_at = datetime.utcnow()
        session.add(user)
        await session.commit()
        await session.refresh(user)
    return user

# Update multiple fields
async def update_user(
    session: AsyncSession,
    user_id: int,
    user_update: UserUpdate
):
    user = await session.get(User, user_id)
    if not user:
        return None

    # Update only provided fields
    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)

    user.updated_at = datetime.utcnow()
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

# Bulk update
async def deactivate_old_users(session: AsyncSession, cutoff_date: datetime):
    statement = (
        select(User)
        .where(User.last_login < cutoff_date)
        .where(User.is_active == True)
    )
    result = await session.exec(statement)
    users = result.all()

    for user in users:
        user.is_active = False

    await session.commit()
    return len(users)
```

**Delete:**
```python
# Delete single record
async def delete_user(session: AsyncSession, user_id: int):
    user = await session.get(User, user_id)
    if user:
        await session.delete(user)
        await session.commit()
        return True
    return False

# Soft delete (mark as deleted)
async def soft_delete_user(session: AsyncSession, user_id: int):
    user = await session.get(User, user_id)
    if user:
        user.is_active = False
        user.deleted_at = datetime.utcnow()
        session.add(user)
        await session.commit()
        return True
    return False
```

### Filtering and Searching

```python
from sqlmodel import select, or_, and_, col

# Simple WHERE clause
async def get_active_users(session: AsyncSession):
    statement = select(User).where(User.is_active == True)
    result = await session.exec(statement)
    return result.all()

# Multiple conditions (AND)
async def get_verified_active_users(session: AsyncSession):
    statement = select(User).where(
        User.is_active == True,
        User.is_verified == True
    )
    result = await session.exec(statement)
    return result.all()

# OR conditions
async def search_users(session: AsyncSession, query: str):
    statement = select(User).where(
        or_(
            User.username.contains(query),
            User.email.contains(query),
            User.full_name.contains(query)
        )
    )
    result = await session.exec(statement)
    return result.all()

# Complex conditions
async def get_premium_users(session: AsyncSession):
    statement = select(User).where(
        and_(
            User.is_active == True,
            or_(
                User.subscription_type == "premium",
                User.subscription_type == "enterprise"
            ),
            User.subscription_expires > datetime.utcnow()
        )
    )
    result = await session.exec(statement)
    return result.all()

# IN operator
async def get_users_by_ids(session: AsyncSession, user_ids: List[int]):
    statement = select(User).where(User.id.in_(user_ids))
    result = await session.exec(statement)
    return result.all()

# LIKE operator
async def search_email_domain(session: AsyncSession, domain: str):
    statement = select(User).where(User.email.like(f"%@{domain}"))
    result = await session.exec(statement)
    return result.all()

# IS NULL / IS NOT NULL
async def get_users_without_profile(session: AsyncSession):
    statement = select(User).where(User.profile_id == None)
    result = await session.exec(statement)
    return result.all()
```

### Sorting and Ordering

```python
from sqlmodel import select, desc

# Order by single column
async def get_users_by_creation(session: AsyncSession):
    statement = select(User).order_by(User.created_at)
    result = await session.exec(statement)
    return result.all()

# Order descending
async def get_newest_users(session: AsyncSession, limit: int = 10):
    statement = select(User).order_by(desc(User.created_at)).limit(limit)
    result = await session.exec(statement)
    return result.all()

# Multiple order columns
async def get_tasks_sorted(session: AsyncSession):
    statement = select(Task).order_by(
        Task.priority.desc(),  # First by priority (high to low)
        Task.due_date.asc()    # Then by due date (earliest first)
    )
    result = await session.exec(statement)
    return result.all()
```

### Joins and Relationships

```python
from sqlmodel import select
from sqlalchemy.orm import selectinload, joinedload

# Eager load relationships (avoid N+1)
async def get_users_with_tasks(session: AsyncSession):
    statement = select(User).options(selectinload(User.tasks))
    result = await session.exec(statement)
    users = result.all()

    # No additional queries when accessing tasks
    for user in users:
        print(f"{user.username}: {len(user.tasks)} tasks")

    return users

# Joined load (single SQL query with JOIN)
async def get_users_with_profiles(session: AsyncSession):
    statement = select(User).options(joinedload(User.profile))
    result = await session.exec(statement)
    return result.unique().all()  # unique() needed with joined loads

# Filter by relationship
async def get_users_with_pending_tasks(session: AsyncSession):
    statement = (
        select(User)
        .join(Task)
        .where(Task.status == "pending")
        .options(selectinload(User.tasks))
    )
    result = await session.exec(statement)
    return result.unique().all()

# Nested relationships
async def get_users_with_tasks_and_comments(session: AsyncSession):
    statement = (
        select(User)
        .options(
            selectinload(User.tasks).selectinload(Task.comments)
        )
    )
    result = await session.exec(statement)
    return result.all()
```

### Aggregations and Grouping

```python
from sqlmodel import select, func, col

# Count
async def count_users(session: AsyncSession):
    statement = select(func.count(User.id))
    result = await session.exec(statement)
    return result.one()

# Count with filter
async def count_active_users(session: AsyncSession):
    statement = select(func.count(User.id)).where(User.is_active == True)
    result = await session.exec(statement)
    return result.one()

# Group by and count
async def count_tasks_by_status(session: AsyncSession):
    statement = (
        select(Task.status, func.count(Task.id))
        .group_by(Task.status)
    )
    result = await session.exec(statement)
    return result.all()  # Returns tuples: [("pending", 5), ("completed", 10)]

# Multiple aggregations
async def get_task_statistics(session: AsyncSession):
    statement = select(
        func.count(Task.id).label("total"),
        func.avg(Task.priority).label("avg_priority"),
        func.max(Task.created_at).label("latest")
    )
    result = await session.exec(statement)
    return result.one()

# Having clause (filter after grouping)
async def get_active_users_with_tasks(session: AsyncSession, min_tasks: int = 5):
    statement = (
        select(User.id, User.username, func.count(Task.id).label("task_count"))
        .join(Task)
        .where(User.is_active == True)
        .group_by(User.id, User.username)
        .having(func.count(Task.id) >= min_tasks)
    )
    result = await session.exec(statement)
    return result.all()
```

### Raw SQL Queries

```python
from sqlalchemy import text

# Execute raw SQL
async def execute_raw_query(session: AsyncSession):
    statement = text("""
        SELECT u.username, COUNT(t.id) as task_count
        FROM user u
        LEFT JOIN task t ON u.id = t.user_id
        WHERE u.is_active = true
        GROUP BY u.id, u.username
        HAVING COUNT(t.id) > :min_tasks
        ORDER BY task_count DESC
    """)

    result = await session.exec(statement, {"min_tasks": 5})
    return result.all()

# Raw SQL with model mapping
async def get_users_raw(session: AsyncSession):
    statement = text("SELECT * FROM user WHERE is_active = true")
    result = await session.exec(statement)

    # Map to model instances
    users = []
    for row in result:
        user = User(**dict(row._mapping))
        users.append(user)

    return users
```

---

## Performance Optimization

### Avoiding N+1 Query Problems

**Problem:** Loading users and accessing their tasks causes N+1 queries.

```python
# ❌ BAD - N+1 queries (1 for users, N for each user's tasks)
async def get_users_with_task_count_slow(session: AsyncSession):
    statement = select(User)
    result = await session.exec(statement)
    users = result.all()  # Query 1

    for user in users:
        # Each iteration triggers a new query!
        print(f"{user.username}: {len(user.tasks)} tasks")  # Queries 2, 3, 4, ...

    return users
```

**Solution 1:** Use `selectinload` (recommended).

```python
# ✅ GOOD - 2 queries total (1 for users, 1 for all tasks)
async def get_users_with_task_count_fast(session: AsyncSession):
    statement = select(User).options(selectinload(User.tasks))
    result = await session.exec(statement)
    users = result.all()

    # No additional queries
    for user in users:
        print(f"{user.username}: {len(user.tasks)} tasks")

    return users
```

**Solution 2:** Use `joinedload` for small relationships.

```python
# ✅ GOOD - 1 query with JOIN
async def get_users_with_profiles(session: AsyncSession):
    statement = select(User).options(joinedload(User.profile))
    result = await session.exec(statement)
    return result.unique().all()
```

**Solution 3:** Use aggregation if you only need counts.

```python
# ✅ BEST for counts - 1 query with GROUP BY
async def get_users_with_task_counts(session: AsyncSession):
    statement = (
        select(
            User,
            func.count(Task.id).label("task_count")
        )
        .outerjoin(Task)
        .group_by(User.id)
    )
    result = await session.exec(statement)
    return result.all()
```

### Index Selection

**When to Create Indexes:**
- ✅ Foreign key columns (usually auto-indexed)
- ✅ Columns frequently used in WHERE clauses
- ✅ Columns used in JOIN conditions
- ✅ Columns used in ORDER BY
- ✅ Unique constraints

**When NOT to Create Indexes:**
- ❌ Columns with low cardinality (few unique values like boolean)
- ❌ Small tables (< 1000 rows)
- ❌ Columns rarely queried
- ❌ Write-heavy tables (indexes slow down INSERT/UPDATE)

```python
class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # ✅ Index foreign keys
    user_id: int = Field(foreign_key="user.id", index=True)

    # ✅ Index frequently filtered columns
    status: str = Field(index=True)
    priority: int = Field(index=True)

    # ✅ Composite index for common query pattern
    __table_args__ = (
        Index("ix_user_status", "user_id", "status"),
    )

    # ❌ Don't index low-cardinality columns alone
    is_completed: bool  # Only 2 possible values

    # ❌ Don't index large text fields
    description: str = Field(sa_column=Column(Text))
```

### Query Optimization Tips

**1. Use `select()` instead of accessing relationships when you don't need full objects:**

```python
# ❌ Loads full User object just to get ID
task = await session.get(Task, task_id)
user_id = task.user.id

# ✅ Get user_id directly from task
task = await session.get(Task, task_id)
user_id = task.user_id
```

**2. Use pagination for large result sets:**

```python
async def get_tasks_paginated(
    session: AsyncSession,
    page: int = 1,
    page_size: int = 20
):
    offset = (page - 1) * page_size

    statement = (
        select(Task)
        .order_by(Task.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )

    result = await session.exec(statement)
    return result.all()
```

**3. Use `exists()` for existence checks:**

```python
from sqlalchemy import exists

# ❌ Loads all data just to check existence
statement = select(User).where(User.email == email)
user = await session.exec(statement).first()
user_exists = user is not None

# ✅ Efficient existence check
statement = select(exists().where(User.email == email))
user_exists = await session.exec(statement).one()
```

**4. Use `defer()` to skip loading large columns:**

```python
from sqlalchemy.orm import defer

# Don't load large description field
statement = select(Task).options(defer(Task.description))
tasks = await session.exec(statement).all()
```

**5. Use `with_for_update()` for row locking in transactions:**

```python
async def decrement_stock(session: AsyncSession, product_id: int, quantity: int):
    # Lock row for update
    statement = (
        select(Product)
        .where(Product.id == product_id)
        .with_for_update()
    )
    result = await session.exec(statement)
    product = result.one()

    if product.stock < quantity:
        raise ValueError("Insufficient stock")

    product.stock -= quantity
    await session.commit()
```

### Connection Pooling

```python
from sqlalchemy.ext.asyncio import create_async_engine

engine = create_async_engine(
    DATABASE_URL,

    # Pool configuration
    pool_size=10,           # Keep 10 connections open
    max_overflow=20,        # Allow up to 30 total connections
    pool_timeout=30,        # Wait 30s for available connection
    pool_recycle=3600,      # Recycle connections after 1 hour
    pool_pre_ping=True,     # Test connections before using

    # Echo SQL for debugging (disable in production)
    echo=False
)
```

---

## Common Model Patterns

### User Model with Authentication

```python
from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    """User model with authentication fields."""

    id: Optional[int] = Field(default=None, primary_key=True)

    # Authentication
    email: str = Field(unique=True, index=True, max_length=255)
    username: str = Field(unique=True, index=True, max_length=50)
    hashed_password: str = Field(max_length=255)

    # Profile
    full_name: Optional[str] = Field(default=None, max_length=100)
    avatar_url: Optional[str] = None

    # Status
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    is_superuser: bool = Field(default=False)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

    # Relationships
    tasks: List["Task"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
```

### Soft Delete Pattern

```python
class SoftDeleteMixin(SQLModel):
    """Mixin for soft delete functionality."""

    is_deleted: bool = Field(default=False, index=True)
    deleted_at: Optional[datetime] = None
    deleted_by: Optional[int] = None

class Task(SoftDeleteMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    user_id: int = Field(foreign_key="user.id")

# Query only non-deleted records
async def get_active_tasks(session: AsyncSession):
    statement = select(Task).where(Task.is_deleted == False)
    result = await session.exec(statement)
    return result.all()

# Soft delete
async def soft_delete_task(session: AsyncSession, task_id: int, user_id: int):
    task = await session.get(Task, task_id)
    if task:
        task.is_deleted = True
        task.deleted_at = datetime.utcnow()
        task.deleted_by = user_id
        session.add(task)
        await session.commit()
```

### Timestamp Mixin

```python
class TimestampMixin(SQLModel):
    """Mixin for automatic timestamp tracking."""

    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

class Task(TimestampMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    # created_at and updated_at inherited from mixin
```

### Audit Trail Pattern

```python
class AuditLog(SQLModel, table=True):
    """Track all changes to important models."""

    id: Optional[int] = Field(default=None, primary_key=True)

    # What changed
    table_name: str = Field(max_length=100, index=True)
    record_id: int
    action: str = Field(max_length=20)  # "create", "update", "delete"

    # Who changed it
    user_id: Optional[int] = Field(foreign_key="user.id", index=True)

    # What was changed
    old_values: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    new_values: Optional[dict] = Field(default=None, sa_column=Column(JSON))

    # When
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

# Usage
async def log_user_update(
    session: AsyncSession,
    user_id: int,
    old_user: dict,
    new_user: dict,
    current_user_id: int
):
    audit = AuditLog(
        table_name="user",
        record_id=user_id,
        action="update",
        user_id=current_user_id,
        old_values=old_user,
        new_values=new_user
    )
    session.add(audit)
    await session.commit()
```

### Polymorphic Models (Inheritance)

```python
# Base notification model
class Notification(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")

    # Discriminator for polymorphism
    type: str = Field(max_length=50, index=True)

    message: str
    is_read: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Specific notification types can extend with additional data
class EmailNotification(SQLModel, table=True):
    __tablename__ = "email_notification"

    id: Optional[int] = Field(default=None, primary_key=True)
    notification_id: int = Field(foreign_key="notification.id", unique=True)

    email_subject: str
    email_body: str
    sent_at: Optional[datetime] = None

class PushNotification(SQLModel, table=True):
    __tablename__ = "push_notification"

    id: Optional[int] = Field(default=None, primary_key=True)
    notification_id: int = Field(foreign_key="notification.id", unique=True)

    device_token: str
    payload: dict = Field(sa_column=Column(JSON))
```

---

## Migration Strategies

### Creating Tables

```python
from sqlmodel import SQLModel, create_engine

# Create all tables
async def init_db():
    async with async_engine.begin() as conn:
        # Create all tables defined in SQLModel.metadata
        await conn.run_sync(SQLModel.metadata.create_all)

# Drop and recreate (development only!)
async def reset_db():
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
        await conn.run_sync(SQLModel.metadata.create_all)
```

### Using Alembic for Migrations

**Setup Alembic:**
```bash
# Install
uv pip install alembic

# Initialize
alembic init alembic
```

**Configure `alembic.ini`:**
```ini
sqlalchemy.url = postgresql+asyncpg://user:password@localhost/dbname
```

**Configure `alembic/env.py`:**
```python
from sqlmodel import SQLModel
from myapp.models import User, Task  # Import all models

target_metadata = SQLModel.metadata

# For async
from sqlalchemy.ext.asyncio import create_async_engine

async def run_migrations_online():
    connectable = create_async_engine(config.get_main_option("sqlalchemy.url"))

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
```

**Create Migration:**
```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Add user table"

# Create empty migration
alembic revision -m "Custom migration"
```

**Apply Migrations:**
```bash
# Upgrade to latest
alembic upgrade head

# Downgrade one version
alembic downgrade -1

# Upgrade to specific version
alembic upgrade abc123
```

**Sample Migration:**
```python
"""Add user table

Revision ID: abc123
"""
from alembic import op
import sqlalchemy as sa
import sqlmodel

def upgrade():
    op.create_table(
        'user',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('username', sa.String(50), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('username')
    )
    op.create_index('ix_user_email', 'user', ['email'])

def downgrade():
    op.drop_index('ix_user_email', 'user')
    op.drop_table('user')
```

---

## Testing Database Code

### Test Database Setup

```python
import pytest
from sqlmodel import SQLModel, create_engine, Session
from sqlmodel.pool import StaticPool

@pytest.fixture(name="session")
def session_fixture():
    """Create in-memory test database."""

    # Use SQLite in-memory database
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool  # Reuse same connection
    )

    # Create tables
    SQLModel.metadata.create_all(engine)

    # Create session
    with Session(engine) as session:
        yield session

    # Cleanup (optional for in-memory DB)
    SQLModel.metadata.drop_all(engine)

@pytest.fixture(name="async_session")
async def async_session_fixture():
    """Create async in-memory test database."""

    from sqlmodel.ext.asyncio.session import AsyncSession, AsyncEngine
    from sqlalchemy.ext.asyncio import create_async_engine

    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    async with AsyncSession(engine) as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)

    await engine.dispose()
```

### Testing CRUD Operations

```python
import pytest
from sqlmodel import Session

def test_create_user(session: Session):
    """Test user creation."""
    user = User(
        email="test@example.com",
        username="testuser",
        hashed_password="hashed"
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    assert user.id is not None
    assert user.email == "test@example.com"

def test_get_user(session: Session):
    """Test user retrieval."""
    # Create user
    user = User(email="test@example.com", username="testuser", hashed_password="hashed")
    session.add(user)
    session.commit()

    # Retrieve user
    retrieved = session.get(User, user.id)
    assert retrieved.email == "test@example.com"

@pytest.mark.asyncio
async def test_update_user(async_session: AsyncSession):
    """Test user update."""
    # Create
    user = User(email="test@example.com", username="testuser", hashed_password="hashed")
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)

    # Update
    user.email = "updated@example.com"
    async_session.add(user)
    await async_session.commit()

    # Verify
    await async_session.refresh(user)
    assert user.email == "updated@example.com"

def test_delete_user(session: Session):
    """Test user deletion."""
    user = User(email="test@example.com", username="testuser", hashed_password="hashed")
    session.add(user)
    session.commit()
    user_id = user.id

    session.delete(user)
    session.commit()

    deleted = session.get(User, user_id)
    assert deleted is None
```

### Testing Relationships

```python
def test_user_tasks_relationship(session: Session):
    """Test one-to-many relationship."""
    # Create user
    user = User(email="test@example.com", username="testuser", hashed_password="hashed")
    session.add(user)
    session.commit()

    # Create tasks
    task1 = Task(title="Task 1", user_id=user.id)
    task2 = Task(title="Task 2", user_id=user.id)
    session.add_all([task1, task2])
    session.commit()

    # Verify relationship
    session.refresh(user)
    assert len(user.tasks) == 2
    assert user.tasks[0].title == "Task 1"

def test_cascade_delete(session: Session):
    """Test cascade deletion."""
    user = User(email="test@example.com", username="testuser", hashed_password="hashed")
    session.add(user)
    session.commit()

    task = Task(title="Task", user_id=user.id)
    session.add(task)
    session.commit()
    task_id = task.id

    # Delete user should delete task
    session.delete(user)
    session.commit()

    deleted_task = session.get(Task, task_id)
    assert deleted_task is None
```

### Testing with Factories

```python
from typing import Optional
import factory
from factory import Factory, Faker

class UserFactory(Factory):
    """Factory for creating test users."""

    class Meta:
        model = User

    email = Faker("email")
    username = Faker("user_name")
    hashed_password = "hashed_password"
    full_name = Faker("name")
    is_active = True

class TaskFactory(Factory):
    """Factory for creating test tasks."""

    class Meta:
        model = Task

    title = Faker("sentence")
    status = "pending"
    priority = 3

# Usage in tests
def test_with_factory(session: Session):
    # Create user with default values
    user = UserFactory()
    session.add(user)
    session.commit()

    # Create user with custom values
    admin = UserFactory(email="admin@example.com", is_superuser=True)
    session.add(admin)
    session.commit()

    # Create related objects
    task = TaskFactory(user_id=user.id)
    session.add(task)
    session.commit()

    assert user.email is not None
    assert admin.is_superuser is True
```

---

## Common Pitfalls to Avoid

### 1. Forgetting to Commit

```python
# ❌ Changes not saved - missing commit
async def create_user_wrong(session: AsyncSession, email: str):
    user = User(email=email, username="test", hashed_password="hash")
    session.add(user)
    # Missing: await session.commit()
    return user

# ✅ Properly committed
async def create_user_correct(session: AsyncSession, email: str):
    user = User(email=email, username="test", hashed_password="hash")
    session.add(user)
    await session.commit()
    await session.refresh(user)  # Get DB-generated values
    return user
```

### 2. Using Lazy-Loaded Relationships After Session Close

```python
# ❌ Session closed before accessing relationship
async def get_user_tasks_wrong(session: AsyncSession, user_id: int):
    user = await session.get(User, user_id)
    # Session context ends here

# Accessing outside session context will fail
user = await get_user_tasks_wrong(session, 1)
print(user.tasks)  # ❌ Error: session is closed

# ✅ Eager load relationships before returning
async def get_user_tasks_correct(session: AsyncSession, user_id: int):
    statement = select(User).where(User.id == user_id).options(selectinload(User.tasks))
    result = await session.exec(statement)
    return result.one()
```

### 3. Not Using unique() with Joined Loads

```python
# ❌ Duplicate results with joinedload
async def get_users_wrong(session: AsyncSession):
    statement = select(User).options(joinedload(User.tasks))
    result = await session.exec(statement)
    return result.all()  # May return duplicate users!

# ✅ Use unique() with joinedload
async def get_users_correct(session: AsyncSession):
    statement = select(User).options(joinedload(User.tasks))
    result = await session.exec(statement)
    return result.unique().all()  # Deduplicates results
```

### 4. Ignoring N+1 Query Problems

```python
# ❌ N+1 queries
async def get_all_users_tasks_wrong(session: AsyncSession):
    users = await session.exec(select(User)).all()

    for user in users:  # Each iteration triggers a query
        print(f"{user.username}: {len(user.tasks)}")

# ✅ Eager load to avoid N+1
async def get_all_users_tasks_correct(session: AsyncSession):
    statement = select(User).options(selectinload(User.tasks))
    users = await session.exec(statement).all()

    for user in users:  # No additional queries
        print(f"{user.username}: {len(user.tasks)}")
```

### 5. Modifying Objects Outside Transaction

```python
# ❌ Modifying detached object
user = await session.get(User, 1)
await session.close()  # Session closed

user.email = "new@example.com"  # ❌ Changes not tracked
# How to save? Need new session!

# ✅ Keep object attached to session
async with async_session_maker() as session:
    user = await session.get(User, 1)
    user.email = "new@example.com"
    session.add(user)  # Re-attach if needed
    await session.commit()
```

### 6. Not Handling Unique Constraint Violations

```python
from sqlalchemy.exc import IntegrityError

# ❌ No error handling
async def create_user_unsafe(session: AsyncSession, email: str):
    user = User(email=email, username="test", hashed_password="hash")
    session.add(user)
    await session.commit()  # May raise IntegrityError if email exists

# ✅ Handle constraint violations
async def create_user_safe(session: AsyncSession, email: str):
    try:
        user = User(email=email, username="test", hashed_password="hash")
        session.add(user)
        await session.commit()
        return user
    except IntegrityError:
        await session.rollback()
        raise ValueError(f"User with email {email} already exists")
```

### 7. Using Sync Code in Async Context

```python
# ❌ Blocking sync call in async function
async def bad_query(session: AsyncSession):
    # session.exec() is sync, will block!
    users = session.exec(select(User)).all()

# ✅ Use async methods
async def good_query(session: AsyncSession):
    result = await session.exec(select(User))
    users = result.all()
```

---

## Decision Trees

### When to Use Eager vs Lazy Loading?

```
Will you access the relationship?
├─ No → Lazy loading (default)
│         - Relationship not loaded until accessed
│         - Saves memory and query time
│
└─ Yes → Will you access it for multiple parent records?
          ├─ Yes → Use selectinload
          │         - 2 queries total (1 for parents, 1 for all children)
          │         - Best for one-to-many with many children
          │
          └─ No (one parent or few children) → Use joinedload
                    - 1 query with JOIN
                    - Best for one-to-one or small one-to-many
                    - Remember to use .unique() on results
```

### Choosing Between SQLModel Classes

```
What do you need?
├─ Database table model → Use SQLModel with table=True
│                          class User(SQLModel, table=True)
│
├─ API request schema → Use SQLModel without table
│                        class UserCreate(SQLModel)
│
├─ API response schema → Use SQLModel without table
│                         class UserRead(SQLModel)
│
└─ Share fields between table and schemas → Use inheritance
                                             class UserBase(SQLModel)
                                             class User(UserBase, table=True)
                                             class UserRead(UserBase)
```

### When to Create an Index?

```
Is it a foreign key column?
├─ Yes → ✅ Create index (usually auto-created)
│
└─ No → Is it frequently used in WHERE/JOIN/ORDER BY?
        ├─ No → ❌ Don't create index
        │
        └─ Yes → Does the column have high cardinality (many unique values)?
                 ├─ No (e.g., boolean, status with 3 values) → ❌ Skip or use partial index
                 │
                 └─ Yes → Is the table write-heavy?
                          ├─ Yes → ⚠️  Consider carefully (indexes slow writes)
                          │
                          └─ No → ✅ Create index
```

---

## Complete Examples

### Example 1: Blog System

```python
from typing import Optional, List
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Index, Column, Text

# Models
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    username: str = Field(unique=True, index=True, max_length=50)
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    posts: List["Post"] = Relationship(back_populates="author")
    comments: List["Comment"] = Relationship(back_populates="author")

class Post(SQLModel, table=True):
    __table_args__ = (
        Index("ix_post_author_published", "author_id", "published_at"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    slug: str = Field(unique=True, index=True, max_length=250)
    content: str = Field(sa_column=Column(Text))

    author_id: int = Field(foreign_key="user.id")

    is_published: bool = Field(default=False, index=True)
    published_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None

    author: User = Relationship(back_populates="posts")
    comments: List["Comment"] = Relationship(
        back_populates="post",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    tags: List["Tag"] = Relationship(
        back_populates="posts",
        link_model="PostTagLink"
    )

class Comment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    content: str = Field(max_length=1000)

    post_id: int = Field(foreign_key="post.id", index=True)
    author_id: int = Field(foreign_key="user.id", index=True)

    created_at: datetime = Field(default_factory=datetime.utcnow)

    post: Post = Relationship(back_populates="comments")
    author: User = Relationship(back_populates="comments")

class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, max_length=50)
    slug: str = Field(unique=True, index=True, max_length=60)

    posts: List[Post] = Relationship(
        back_populates="tags",
        link_model="PostTagLink"
    )

class PostTagLink(SQLModel, table=True):
    __tablename__ = "post_tag_link"

    post_id: int = Field(foreign_key="post.id", primary_key=True)
    tag_id: int = Field(foreign_key="tag.id", primary_key=True)

# API Operations
async def create_post(
    session: AsyncSession,
    title: str,
    content: str,
    author_id: int,
    tag_names: List[str]
):
    """Create a new blog post with tags."""

    # Create slug from title
    slug = title.lower().replace(" ", "-")

    # Create post
    post = Post(
        title=title,
        slug=slug,
        content=content,
        author_id=author_id
    )
    session.add(post)
    await session.flush()  # Get post.id without committing

    # Add tags (create if needed)
    for tag_name in tag_names:
        tag_slug = tag_name.lower().replace(" ", "-")

        # Get or create tag
        statement = select(Tag).where(Tag.slug == tag_slug)
        result = await session.exec(statement)
        tag = result.first()

        if not tag:
            tag = Tag(name=tag_name, slug=tag_slug)
            session.add(tag)
            await session.flush()

        # Link post and tag
        link = PostTagLink(post_id=post.id, tag_id=tag.id)
        session.add(link)

    await session.commit()
    await session.refresh(post)
    return post

async def get_published_posts(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 10
):
    """Get paginated published posts with author and tags."""

    statement = (
        select(Post)
        .where(Post.is_published == True)
        .options(selectinload(Post.author))
        .options(selectinload(Post.tags))
        .order_by(Post.published_at.desc())
        .offset(skip)
        .limit(limit)
    )

    result = await session.exec(statement)
    return result.all()

async def get_post_with_comments(session: AsyncSession, post_slug: str):
    """Get post with all comments and authors."""

    statement = (
        select(Post)
        .where(Post.slug == post_slug)
        .options(selectinload(Post.author))
        .options(selectinload(Post.comments).selectinload(Comment.author))
        .options(selectinload(Post.tags))
    )

    result = await session.exec(statement)
    return result.first()

async def add_comment(
    session: AsyncSession,
    post_id: int,
    author_id: int,
    content: str
):
    """Add comment to post."""

    comment = Comment(
        post_id=post_id,
        author_id=author_id,
        content=content
    )

    session.add(comment)
    await session.commit()
    await session.refresh(comment)
    return comment
```

### Example 2: E-commerce Order System

```python
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Index

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)
    description: Optional[str] = None
    price: Decimal = Field(max_digits=10, decimal_places=2)
    stock: int = Field(default=0, ge=0)
    is_active: bool = Field(default=True)

    order_items: List["OrderItem"] = Relationship(back_populates="product")

class Order(SQLModel, table=True):
    __table_args__ = (
        Index("ix_order_user_status", "user_id", "status"),
        Index("ix_order_created", "created_at"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)

    status: str = Field(default="pending", max_length=20)  # pending, paid, shipped, delivered, cancelled
    total_amount: Decimal = Field(max_digits=10, decimal_places=2, default=Decimal("0.00"))

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    paid_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None

    user: "User" = Relationship(back_populates="orders")
    items: List["OrderItem"] = Relationship(
        back_populates="order",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )

class OrderItem(SQLModel, table=True):
    __tablename__ = "order_item"
    __table_args__ = (
        Index("ix_orderitem_order_product", "order_id", "product_id", unique=True),
    )

    id: Optional[int] = Field(default=None, primary_key=True)

    order_id: int = Field(foreign_key="order.id")
    product_id: int = Field(foreign_key="product.id")

    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(max_digits=10, decimal_places=2)

    order: Order = Relationship(back_populates="items")
    product: Product = Relationship(back_populates="order_items")

# Operations
async def create_order(
    session: AsyncSession,
    user_id: int,
    items: List[dict]  # [{"product_id": 1, "quantity": 2}, ...]
):
    """Create order with transaction safety."""

    try:
        # Create order
        order = Order(user_id=user_id)
        session.add(order)
        await session.flush()  # Get order ID

        total = Decimal("0.00")

        # Add items and update stock
        for item_data in items:
            product_id = item_data["product_id"]
            quantity = item_data["quantity"]

            # Lock product row for update
            statement = (
                select(Product)
                .where(Product.id == product_id)
                .with_for_update()
            )
            result = await session.exec(statement)
            product = result.one()

            # Check stock
            if product.stock < quantity:
                raise ValueError(f"Insufficient stock for {product.name}")

            # Update stock
            product.stock -= quantity

            # Create order item
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=quantity,
                unit_price=product.price
            )
            session.add(order_item)

            # Update total
            total += product.price * quantity

        # Set order total
        order.total_amount = total

        # Commit transaction
        await session.commit()
        await session.refresh(order)

        return order

    except Exception:
        await session.rollback()
        raise

async def get_user_orders(
    session: AsyncSession,
    user_id: int,
    status: Optional[str] = None
):
    """Get user's orders with items and products."""

    statement = (
        select(Order)
        .where(Order.user_id == user_id)
        .options(
            selectinload(Order.items).selectinload(OrderItem.product)
        )
        .order_by(Order.created_at.desc())
    )

    if status:
        statement = statement.where(Order.status == status)

    result = await session.exec(statement)
    return result.all()

async def get_order_summary(session: AsyncSession, order_id: int):
    """Get detailed order information."""

    statement = (
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.user))
        .options(selectinload(Order.items).selectinload(OrderItem.product))
    )

    result = await session.exec(statement)
    order = result.first()

    if not order:
        return None

    return {
        "order_id": order.id,
        "user": {
            "id": order.user.id,
            "email": order.user.email,
        },
        "status": order.status,
        "total_amount": float(order.total_amount),
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "product_name": item.product.name,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price),
                "subtotal": float(item.unit_price * item.quantity),
            }
            for item in order.items
        ]
    }
```

---

## Summary

**Key Takeaways:**

1. **Use SQLModel's dual nature:** Define models once for both validation and ORM
2. **Separate table and API models:** Keep sensitive fields out of API responses
3. **Eager load relationships:** Avoid N+1 queries with `selectinload` or `joinedload`
4. **Index strategically:** Index foreign keys and frequently queried columns
5. **Use transactions:** Wrap critical operations in try/except with rollback
6. **Test thoroughly:** Use in-memory databases for fast, isolated tests
7. **Plan migrations:** Use Alembic for production schema changes
8. **Monitor queries:** Use `echo=True` during development to see generated SQL

**Performance Checklist:**
- ✅ Use connection pooling
- ✅ Eager load relationships when needed
- ✅ Create indexes on frequently queried columns
- ✅ Use pagination for large result sets
- ✅ Use `exists()` for existence checks
- ✅ Profile slow queries with EXPLAIN ANALYZE

**Security Checklist:**
- ✅ Never expose `hashed_password` in API responses
- ✅ Use parameterized queries (SQLModel does this automatically)
- ✅ Validate input with Pydantic models
- ✅ Use proper authentication and authorization
- ✅ Implement rate limiting on endpoints
- ✅ Use `with_for_update()` for concurrent writes

This guide covers the essential patterns for building production-ready database applications with SQLModel and FastAPI. Refer to specific sections as needed for implementation details.
