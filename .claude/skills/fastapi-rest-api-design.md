# FastAPI REST API Design & Implementation Guide

A comprehensive reference for designing and implementing production-grade REST APIs using FastAPI, following industry best practices and conventions.

---

## Table of Contents

1. [API Design Principles](#api-design-principles)
2. [FastAPI Implementation Patterns](#fastapi-implementation-patterns)
3. [Request/Response Schema Design](#requestresponse-schema-design)
4. [Authentication & Authorization](#authentication--authorization)
5. [Error Handling](#error-handling)
6. [Performance Optimization](#performance-optimization)
7. [Documentation Best Practices](#documentation-best-practices)
8. [Common Endpoint Patterns](#common-endpoint-patterns)
9. [Security Considerations](#security-considerations)
10. [Common Pitfalls to Avoid](#common-pitfalls-to-avoid)
11. [Decision Trees](#decision-trees)
12. [Complete Examples](#complete-examples)

---

## API Design Principles

### RESTful Resource Naming Conventions

**Rules:**
- Use **plural nouns** for resource collections: `/users`, `/tasks`, `/sessions`
- Use **hierarchical structure** for related resources: `/users/{user_id}/tasks`
- Use **lowercase letters** with **hyphens** for multi-word resources: `/study-sessions`
- Avoid verbs in URLs (use HTTP methods instead): ❌ `/getUsers` → ✅ `/users` with GET
- Keep URLs short and intuitive

**Examples:**
```
✅ GET    /api/v1/users              # List users
✅ POST   /api/v1/users              # Create user
✅ GET    /api/v1/users/123          # Get specific user
✅ PUT    /api/v1/users/123          # Replace user
✅ PATCH  /api/v1/users/123          # Update user fields
✅ DELETE /api/v1/users/123          # Delete user
✅ GET    /api/v1/users/123/tasks    # Get tasks for user 123

❌ GET    /api/v1/getUsers
❌ POST   /api/v1/createUser
❌ GET    /api/v1/user/123           # Should be plural
```

### HTTP Method Usage

| Method | Idempotent | Safe | Use Case | Request Body | Response Body |
|--------|------------|------|----------|--------------|---------------|
| GET | ✅ | ✅ | Retrieve resource(s) | ❌ No | ✅ Yes |
| POST | ❌ | ❌ | Create new resource | ✅ Yes | ✅ Yes (created resource) |
| PUT | ✅ | ❌ | Replace entire resource | ✅ Yes | ✅ Yes (updated resource) |
| PATCH | ❌* | ❌ | Update partial resource | ✅ Yes | ✅ Yes (updated resource) |
| DELETE | ✅ | ❌ | Remove resource | ❌ Optional | ✅ Optional |

*PATCH can be designed to be idempotent

**Method Selection Guidelines:**
- **GET:** Read-only operations, no side effects, cacheable
- **POST:** Create new resources, non-idempotent operations, form submissions
- **PUT:** Complete replacement of resource (all fields required)
- **PATCH:** Partial updates (only changed fields)
- **DELETE:** Resource removal

### Status Code Selection

**Success Codes:**
- `200 OK` - Successful GET, PUT, PATCH, or DELETE with response body
- `201 Created` - Successful POST that creates a resource (include `Location` header)
- `204 No Content` - Successful operation with no response body (common for DELETE)

**Client Error Codes:**
- `400 Bad Request` - Malformed request syntax or invalid request message
- `401 Unauthorized` - Authentication required or failed (missing/invalid token)
- `403 Forbidden` - Authenticated but not authorized for this resource
- `404 Not Found` - Resource does not exist
- `409 Conflict` - Request conflicts with current state (e.g., duplicate email)
- `422 Unprocessable Entity` - Validation errors (well-formed but semantically invalid)

**Server Error Codes:**
- `500 Internal Server Error` - Unexpected server error
- `503 Service Unavailable` - Server temporarily unavailable

**Status Code Decision Tree:**
```
Was request successful?
├─ Yes → Did we create a resource?
│         ├─ Yes → 201 Created (with Location header)
│         └─ No → Do we return data?
│                 ├─ Yes → 200 OK
│                 └─ No → 204 No Content
└─ No → Is it client's fault?
        ├─ Yes → Is request malformed?
        │        ├─ Yes → 400 Bad Request
        │        └─ No → Are they authenticated?
        │                 ├─ No → 401 Unauthorized
        │                 └─ Yes → Are they authorized?
        │                          ├─ No → 403 Forbidden
        │                          └─ Yes → Does resource exist?
        │                                   ├─ No → 404 Not Found
        │                                   └─ Yes → Validation failed?
        │                                            ├─ Yes → 422 Unprocessable Entity
        │                                            └─ No → Conflict → 409 Conflict
        └─ No → 500 Internal Server Error
```

### Versioning Strategies

**URL-Based Versioning (Recommended for FastAPI):**
```python
# Pros: Explicit, easy to route, clear in documentation
# Cons: URL duplication

from fastapi import APIRouter

router_v1 = APIRouter(prefix="/api/v1")
router_v2 = APIRouter(prefix="/api/v2")

@router_v1.get("/users")
async def get_users_v1():
    """Old version"""
    pass

@router_v2.get("/users")
async def get_users_v2():
    """New version with pagination"""
    pass
```

**Header-Based Versioning:**
```python
# Pros: Clean URLs, version as metadata
# Cons: Less discoverable, harder to test in browser

from fastapi import Header, HTTPException

@app.get("/api/users")
async def get_users(api_version: str = Header(default="1.0", alias="X-API-Version")):
    if api_version == "1.0":
        return get_users_v1()
    elif api_version == "2.0":
        return get_users_v2()
    else:
        raise HTTPException(status_code=400, detail="Unsupported API version")
```

**Recommendation:** Use URL-based versioning (`/api/v1/`) for public APIs and microservices.

### Response Format Consistency

**Direct Response (Recommended for most cases):**
```json
// GET /api/v1/users/123
{
  "id": 123,
  "name": "John Doe",
  "email": "john@example.com",
  "created_at": "2025-01-15T10:30:00Z"
}
```

**Envelope Pattern (for metadata-heavy responses):**
```json
// GET /api/v1/users?page=1&per_page=20
{
  "data": [...],
  "meta": {
    "total": 150,
    "page": 1,
    "per_page": 20,
    "total_pages": 8
  },
  "links": {
    "self": "/api/v1/users?page=1",
    "next": "/api/v1/users?page=2",
    "prev": null
  }
}
```

**Error Response Format (Consistent across all endpoints):**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": [
      {
        "field": "email",
        "message": "Invalid email format"
      }
    ]
  }
}
```

### Pagination Patterns

**Offset-Based Pagination (Simple, UI-friendly):**
```python
# Use for: User-facing applications with page numbers
# Pros: Easy to implement, jump to any page
# Cons: Performance degrades with large offsets, inconsistent during concurrent writes

from typing import List
from fastapi import Query

@app.get("/api/v1/users")
async def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100)
) -> dict:
    offset = (page - 1) * per_page
    users = await db.query(User).offset(offset).limit(per_page).all()
    total = await db.query(User).count()

    return {
        "data": users,
        "meta": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page
        }
    }
```

**Cursor-Based Pagination (Efficient, consistent):**
```python
# Use for: High-volume APIs, real-time feeds, infinite scroll
# Pros: Consistent results, O(1) performance, handles concurrent writes
# Cons: Can't jump to arbitrary pages, requires indexed cursor field

from typing import Optional
from datetime import datetime

@app.get("/api/v1/tasks")
async def list_tasks(
    cursor: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100)
) -> dict:
    query = db.query(Task).order_by(Task.created_at.desc())

    if cursor:
        # Decode cursor (base64 encoded timestamp)
        cursor_time = decode_cursor(cursor)
        query = query.filter(Task.created_at < cursor_time)

    tasks = await query.limit(limit + 1).all()

    has_more = len(tasks) > limit
    if has_more:
        tasks = tasks[:limit]
        next_cursor = encode_cursor(tasks[-1].created_at)
    else:
        next_cursor = None

    return {
        "data": tasks,
        "pagination": {
            "next_cursor": next_cursor,
            "has_more": has_more
        }
    }
```

### Filtering, Sorting, and Search

**Query Parameter Conventions:**
```python
from typing import Optional, List
from enum import Enum

class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"

@app.get("/api/v1/tasks")
async def list_tasks(
    # Filtering
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[int] = None,
    created_after: Optional[datetime] = None,

    # Search (full-text or LIKE)
    search: Optional[str] = None,

    # Sorting
    sort_by: str = "created_at",
    sort_order: SortOrder = SortOrder.desc,

    # Pagination
    page: int = 1,
    per_page: int = 20
):
    query = db.query(Task)

    # Apply filters
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if assigned_to:
        query = query.filter(Task.assigned_to_id == assigned_to)
    if created_after:
        query = query.filter(Task.created_at >= created_after)

    # Apply search
    if search:
        query = query.filter(Task.title.ilike(f"%{search}%"))

    # Apply sorting
    sort_column = getattr(Task, sort_by)
    if sort_order == SortOrder.desc:
        sort_column = sort_column.desc()
    query = query.order_by(sort_column)

    # Paginate
    total = await query.count()
    offset = (page - 1) * per_page
    tasks = await query.offset(offset).limit(per_page).all()

    return {"data": tasks, "meta": {"total": total, "page": page, "per_page": per_page}}
```

### HATEOAS Principles

**When to Include Resource Links:**
- Pagination links (next, prev, first, last)
- Related resource links
- Action links (transitions available from current state)

**Example:**
```json
{
  "id": 123,
  "title": "Complete API documentation",
  "status": "in_progress",
  "_links": {
    "self": "/api/v1/tasks/123",
    "user": "/api/v1/users/456",
    "comments": "/api/v1/tasks/123/comments",
    "complete": {
      "href": "/api/v1/tasks/123/complete",
      "method": "POST"
    }
  }
}
```

**FastAPI Implementation:**
```python
from pydantic import BaseModel, computed_field

class TaskResponse(BaseModel):
    id: int
    title: str
    status: str

    @computed_field
    @property
    def _links(self) -> dict:
        return {
            "self": f"/api/v1/tasks/{self.id}",
            "user": f"/api/v1/users/{self.user_id}",
            "comments": f"/api/v1/tasks/{self.id}/comments"
        }
```

---

## FastAPI Implementation Patterns

### Router Organization

**Modular Structure:**
```python
# app/routers/tasks.py
from fastapi import APIRouter, Depends
from app.dependencies import get_db, get_current_user

router = APIRouter(
    prefix="/api/v1/tasks",
    tags=["tasks"],
    dependencies=[Depends(get_current_user)]  # Apply to all endpoints
)

@router.get("/", response_model=List[TaskResponse])
async def list_tasks():
    pass

@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task():
    pass

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int):
    pass

# app/main.py
from fastapi import FastAPI
from app.routers import tasks, users, auth

app = FastAPI(title="StudyFlow API", version="1.0.0")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)
```

### Path Operation Function Signatures

**Complete Type Hints:**
```python
from typing import Annotated
from fastapi import Depends, Path, Query, Body
from sqlalchemy.orm import Session

@router.post("/{task_id}/comments", response_model=CommentResponse, status_code=201)
async def create_comment(
    # Path parameters with validation
    task_id: Annotated[int, Path(gt=0, description="Task ID")],

    # Request body with validation
    comment: Annotated[CommentCreate, Body(...)],

    # Query parameters (optional)
    notify: Annotated[bool, Query(default=True, description="Send notification")],

    # Dependencies
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
) -> CommentResponse:
    """
    Create a new comment on a task.

    - **task_id**: ID of the task to comment on
    - **comment**: Comment content and metadata
    - **notify**: Whether to notify task assignee
    """
    # Implementation
    pass
```

### Dependency Injection Patterns

**Common Dependencies:**
```python
# app/dependencies.py
from typing import Annotated, Generator
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import User
from app.security import decode_access_token

# Database session dependency
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Authentication dependency
security = HTTPBearer()

async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[Session, Depends(get_db)]
) -> User:
    token = credentials.credentials
    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="User account is deactivated")

    return user

# Active user dependency (builds on get_current_user)
async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user")
    return current_user

# Permission-based dependency
def require_permission(permission: str):
    async def permission_checker(
        current_user: Annotated[User, Depends(get_current_user)]
    ) -> User:
        if not current_user.has_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission}' required"
            )
        return current_user
    return permission_checker

# Usage in routes
@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    current_user: Annotated[User, Depends(require_permission("tasks:delete"))]
):
    pass
```

### Request Validation with Pydantic

**Custom Validators:**
```python
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional
from datetime import datetime
import re

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    due_date: Optional[datetime] = None
    priority: str = Field(..., pattern="^(low|medium|high|urgent)$")
    tags: list[str] = Field(default_factory=list, max_length=10)

    @field_validator("title")
    @classmethod
    def title_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Title cannot be empty or whitespace")
        return v.strip()

    @field_validator("tags")
    @classmethod
    def tags_must_be_valid(cls, v: list[str]) -> list[str]:
        if len(v) != len(set(v)):
            raise ValueError("Duplicate tags are not allowed")

        tag_pattern = re.compile(r"^[a-z0-9-]+$")
        for tag in v:
            if not tag_pattern.match(tag):
                raise ValueError(f"Tag '{tag}' must contain only lowercase letters, numbers, and hyphens")

        return v

    @model_validator(mode="after")
    def check_due_date(self):
        if self.due_date and self.due_date < datetime.now():
            raise ValueError("Due date cannot be in the past")
        return self
```

### Response Models with Serialization

**Field Exclusion and Configuration:**
```python
from pydantic import BaseModel, ConfigDict, computed_field
from datetime import datetime
from typing import Optional

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # Pydantic V2

    id: int
    email: str
    full_name: str
    is_active: bool
    created_at: datetime

    # Exclude sensitive fields - never include hashed_password
    # This is done by simply not including them in the schema

    @computed_field
    @property
    def display_name(self) -> str:
        return self.full_name or self.email.split("@")[0]

class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

    # Nested response with selected fields only
    user: UserResponse

    # Computed field
    @computed_field
    @property
    def is_overdue(self) -> bool:
        if not self.due_date:
            return False
        return self.due_date < datetime.now() and self.status != "completed"
```

### Status Code Specification

```python
from fastapi import status

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate):
    """Returns 201 with created resource"""
    pass

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int):
    """Returns 200 by default"""
    pass

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int):
    """Returns 204 with no content"""
    pass
```

### OpenAPI Metadata and Documentation

```python
from fastapi import FastAPI, APIRouter

app = FastAPI(
    title="StudyFlow API",
    description="AI-powered study companion API",
    version="1.0.0",
    contact={
        "name": "StudyFlow Team",
        "email": "api@studyflow.com"
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    }
)

router = APIRouter(
    prefix="/api/v1/tasks",
    tags=["tasks"]
)

@router.post(
    "/",
    response_model=TaskResponse,
    status_code=201,
    summary="Create a new task",
    description="Create a new task with title, description, due date, and priority",
    response_description="The created task",
    responses={
        201: {
            "description": "Task created successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 123,
                        "title": "Complete API documentation",
                        "status": "pending",
                        "priority": "high"
                    }
                }
            }
        },
        422: {
            "description": "Validation error",
            "content": {
                "application/json": {
                    "example": {
                        "error": {
                            "code": "VALIDATION_ERROR",
                            "message": "Invalid input data",
                            "details": [
                                {"field": "title", "message": "Title is required"}
                            ]
                        }
                    }
                }
            }
        }
    }
)
async def create_task(task: TaskCreate):
    """
    Create a new task with all required information:

    - **title**: Task title (1-200 characters)
    - **description**: Optional detailed description
    - **due_date**: Optional due date (ISO 8601 format)
    - **priority**: One of: low, medium, high, urgent
    - **tags**: List of tags (lowercase, alphanumeric with hyphens)
    """
    pass
```

### Background Tasks

```python
from fastapi import BackgroundTasks

async def send_email_notification(email: str, task_title: str):
    """Send email notification - runs in background"""
    # Simulate email sending
    await asyncio.sleep(2)
    print(f"Email sent to {email} about task: {task_title}")

@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
    task: TaskCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    # Create task synchronously
    new_task = Task(**task.dict(), user_id=current_user.id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    # Send notification in background (doesn't block response)
    background_tasks.add_task(
        send_email_notification,
        current_user.email,
        new_task.title
    )

    return new_task
```

---

## Request/Response Schema Design

### Separating Request from Response Schemas

```python
# Base schema with common fields
class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: str = Field(..., pattern="^(low|medium|high|urgent)$")

# Create schema - all fields required (except optional ones)
class TaskCreate(TaskBase):
    due_date: Optional[datetime] = None
    assigned_to: Optional[int] = None

# Update schema - all fields optional (partial updates)
class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Optional[str] = Field(None, pattern="^(low|medium|high|urgent)$")
    due_date: Optional[datetime] = None
    status: Optional[str] = None

# Response schema - includes computed/database fields
class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    user_id: int

    @computed_field
    @property
    def is_overdue(self) -> bool:
        if not self.due_date:
            return False
        return self.due_date < datetime.now() and self.status != "completed"
```

### Create vs. Update Schema Patterns

```python
# Create: Required fields for new resource
class UserCreate(BaseModel):
    email: str = Field(..., pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=1)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        return v

# Update: All fields optional for partial updates
class UserUpdate(BaseModel):
    email: Optional[str] = Field(None, pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    full_name: Optional[str] = Field(None, min_length=1)
    # Note: Password updates typically handled separately with current password verification

# Response: Read-only fields included, sensitive fields excluded
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    is_active: bool
    created_at: datetime
    # Never include: hashed_password, password_reset_token, etc.
```

### Nested Resource Handling

**Embedded Resources (Full Details):**
```python
class CommentResponse(BaseModel):
    id: int
    content: str
    created_at: datetime
    user: UserResponse  # Embedded user details

class TaskDetailResponse(BaseModel):
    id: int
    title: str
    status: str
    user: UserResponse  # Embedded user
    comments: List[CommentResponse]  # Embedded comments
```

**ID References (Minimal Data):**
```python
class TaskListResponse(BaseModel):
    """Use for list endpoints to reduce payload size"""
    id: int
    title: str
    status: str
    user_id: int  # Just the ID, not full user object
    comment_count: int  # Aggregate instead of full list
```

**Decision Guide:**
- Use **embedded resources** for detail endpoints (`GET /tasks/{id}`)
- Use **ID references** for list endpoints (`GET /tasks`)
- Use **selective embedding** for related resources frequently needed together

### DateTime Serialization

```python
from datetime import datetime
from pydantic import BaseModel, field_serializer

class TaskResponse(BaseModel):
    created_at: datetime
    due_date: Optional[datetime]

    @field_serializer("created_at", "due_date")
    def serialize_datetime(self, dt: Optional[datetime]) -> Optional[str]:
        """Serialize to ISO 8601 format with UTC timezone"""
        if dt is None:
            return None
        # Ensure UTC and format as ISO 8601
        return dt.isoformat() + "Z" if dt.tzinfo is None else dt.isoformat()

# Output: "2025-01-15T10:30:00Z"
```

### Handling Null Values and Optional Fields

```python
from typing import Optional
from pydantic import BaseModel

class TaskUpdate(BaseModel):
    title: Optional[str] = None  # Can be omitted from request
    description: Optional[str] = None  # Can be omitted or explicitly set to null

    # To distinguish between "not provided" and "set to null", use a sentinel
    class Config:
        # This allows clients to send {"description": null} to clear the field
        # vs not sending "description" at all to leave it unchanged
        pass

# In the route handler:
@router.patch("/{task_id}")
async def update_task(task_id: int, update: TaskUpdate):
    update_data = update.model_dump(exclude_unset=True)  # Only fields provided
    # If description is in update_data and is None, clear it
    # If description is not in update_data, don't touch it
```

### Pagination Response Wrappers

```python
from typing import Generic, TypeVar, List
from pydantic import BaseModel

T = TypeVar("T")

class PaginatedResponse(BaseModel, Generic[T]):
    data: List[T]
    meta: dict
    links: Optional[dict] = None

    @classmethod
    def create(
        cls,
        data: List[T],
        total: int,
        page: int,
        per_page: int,
        base_url: str
    ):
        total_pages = (total + per_page - 1) // per_page

        return cls(
            data=data,
            meta={
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": total_pages
            },
            links={
                "self": f"{base_url}?page={page}&per_page={per_page}",
                "first": f"{base_url}?page=1&per_page={per_page}",
                "last": f"{base_url}?page={total_pages}&per_page={per_page}",
                "next": f"{base_url}?page={page + 1}&per_page={per_page}" if page < total_pages else None,
                "prev": f"{base_url}?page={page - 1}&per_page={per_page}" if page > 1 else None
            }
        )

# Usage
@router.get("/")
async def list_tasks(page: int = 1, per_page: int = 20):
    total = db.query(Task).count()
    tasks = db.query(Task).offset((page - 1) * per_page).limit(per_page).all()

    return PaginatedResponse[TaskResponse].create(
        data=[TaskResponse.model_validate(t) for t in tasks],
        total=total,
        page=page,
        per_page=per_page,
        base_url="/api/v1/tasks"
    )
```

---

## Authentication & Authorization

### Protecting Endpoints with Authentication

```python
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

# All tasks endpoints require authentication
router = APIRouter(
    prefix="/api/v1/tasks",
    tags=["tasks"],
    dependencies=[Depends(get_current_user)]  # Applied to all routes
)

# Or per-endpoint
@router.get("/{task_id}")
async def get_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)]
):
    pass
```

### Role-Based Access Control (RBAC)

```python
# app/models/user.py
from enum import Enum
from sqlalchemy import Column, String, Table, ForeignKey
from sqlalchemy.orm import relationship

class RoleEnum(str, Enum):
    STUDENT = "student"
    INSTRUCTOR = "instructor"
    ADMIN = "admin"

# Many-to-many: User <-> Role
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("role_id", ForeignKey("roles.id"), primary_key=True)
)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    roles = relationship("Role", secondary=user_roles, back_populates="users")

    def has_role(self, role_name: str) -> bool:
        return any(role.name == role_name for role in self.roles)

    def has_permission(self, permission: str) -> bool:
        for role in self.roles:
            if permission in role.permissions:
                return True
        return False

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    permissions = Column(JSON, default=list)  # ["tasks:read", "tasks:write", ...]
    users = relationship("User", secondary=user_roles, back_populates="roles")

# app/dependencies.py
def require_role(allowed_roles: List[str]):
    async def role_checker(
        current_user: Annotated[User, Depends(get_current_user)]
    ) -> User:
        if not any(current_user.has_role(role) for role in allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required role: {' or '.join(allowed_roles)}"
            )
        return current_user
    return role_checker

# Usage
@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    current_user: Annotated[User, Depends(require_role(["admin", "instructor"]))]
):
    """Only admins and instructors can delete tasks"""
    pass
```

### OAuth2 Password Bearer Authentication

```python
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import datetime, timedelta
import jwt

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

SECRET_KEY = "your-secret-key"  # Use environment variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception

    return user

@router.post("/auth/login")
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}
```

### Handling Authentication Errors

```python
# 401 Unauthorized - Missing or invalid credentials
@router.get("/me")
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    If token is missing or invalid: 401 Unauthorized
    If token is valid: 200 OK with user profile
    """
    return current_user

# 403 Forbidden - Valid credentials but insufficient permissions
@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    current_user: User = Depends(require_role(["admin"]))
):
    """
    If token is missing/invalid: 401 Unauthorized
    If user doesn't have admin role: 403 Forbidden
    If user has admin role: 200 OK (delete succeeds)
    """
    pass
```

### Rate Limiting

```python
from fastapi import Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@router.post("/auth/login")
@limiter.limit("5/minute")  # Max 5 login attempts per minute
async def login(request: Request, form_data: OAuth2PasswordRequestForm = Depends()):
    """Rate-limited to prevent brute force attacks"""
    pass

@router.post("/auth/register")
@limiter.limit("3/hour")  # Max 3 registrations per hour from same IP
async def register(request: Request, user: UserCreate):
    """Rate-limited to prevent abuse"""
    pass
```

---

## Error Handling

### Consistent Error Response Format

```python
# app/schemas/error.py
from pydantic import BaseModel
from typing import List, Optional

class ErrorDetail(BaseModel):
    field: Optional[str] = None
    message: str
    code: Optional[str] = None

class ErrorResponse(BaseModel):
    error: dict

    @classmethod
    def create(
        cls,
        code: str,
        message: str,
        details: Optional[List[ErrorDetail]] = None
    ):
        return cls(
            error={
                "code": code,
                "message": message,
                "details": details or []
            }
        )

# Usage
raise HTTPException(
    status_code=422,
    detail=ErrorResponse.create(
        code="VALIDATION_ERROR",
        message="Invalid input data",
        details=[
            ErrorDetail(field="email", message="Invalid email format"),
            ErrorDetail(field="password", message="Password too short")
        ]
    ).model_dump()
)
```

### Validation Error Responses (422)

```python
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Custom validation error handler for consistent 422 responses"""
    details = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"] if loc != "body")
        details.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid input data",
                "details": details
            }
        }
    )
```

### Business Logic Error Responses

```python
# app/exceptions.py
class AppException(Exception):
    """Base exception for application errors"""
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code

class ResourceNotFoundError(AppException):
    def __init__(self, resource: str, resource_id: int):
        super().__init__(
            code="RESOURCE_NOT_FOUND",
            message=f"{resource} with ID {resource_id} not found",
            status_code=404
        )

class DuplicateResourceError(AppException):
    def __init__(self, resource: str, field: str, value: str):
        super().__init__(
            code="DUPLICATE_RESOURCE",
            message=f"{resource} with {field}='{value}' already exists",
            status_code=409
        )

class InsufficientPermissionsError(AppException):
    def __init__(self, action: str):
        super().__init__(
            code="INSUFFICIENT_PERMISSIONS",
            message=f"You don't have permission to {action}",
            status_code=403
        )

# Exception handler
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message
            }
        }
    )

# Usage
@router.get("/{task_id}")
async def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise ResourceNotFoundError("Task", task_id)
    return task
```

### Generic Error Handler

```python
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Catch-all for unexpected errors"""
    # Log the full exception for debugging
    import traceback
    print(f"Unhandled exception: {exc}")
    print(traceback.format_exc())

    # Return generic error to client (don't leak implementation details)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please try again later."
            }
        }
    )
```

---

## Performance Optimization

### Async Route Handlers

```python
# ❌ Blocking (blocks event loop)
@router.get("/tasks")
def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()  # Synchronous DB call
    return tasks

# ✅ Non-blocking (async I/O)
@router.get("/tasks")
async def get_tasks(db: AsyncSession = Depends(get_async_db)):
    result = await db.execute(select(Task))  # Async DB call
    tasks = result.scalars().all()
    return tasks

# ❌ Don't use async for CPU-bound work
@router.get("/compute")
async def heavy_computation():
    result = sum(i ** 2 for i in range(10_000_000))  # Blocks event loop!
    return result

# ✅ Use sync or offload to thread pool
from concurrent.futures import ThreadPoolExecutor
executor = ThreadPoolExecutor(max_workers=4)

@router.get("/compute")
async def heavy_computation():
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(executor, lambda: sum(i ** 2 for i in range(10_000_000)))
    return result
```

### Preventing N+1 Queries

```python
from sqlalchemy.orm import selectinload, joinedload

# ❌ N+1 Query Problem
@router.get("/tasks")
async def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()  # 1 query
    for task in tasks:
        print(task.user.name)  # N queries (one per task)!
    return tasks

# ✅ Eager Loading with selectinload (separate query)
@router.get("/tasks")
async def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).options(selectinload(Task.user)).all()  # 2 queries total
    for task in tasks:
        print(task.user.name)  # No additional queries
    return tasks

# ✅ Eager Loading with joinedload (single query with JOIN)
@router.get("/tasks")
async def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).options(joinedload(Task.user)).all()  # 1 query with JOIN
    for task in tasks:
        print(task.user.name)  # No additional queries
    return tasks
```

### Response Caching

```python
from fastapi import Header
from datetime import datetime
import hashlib

@router.get("/tasks/{task_id}")
async def get_task(
    task_id: int,
    if_none_match: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404)

    # Generate ETag based on updated_at timestamp
    etag = hashlib.md5(task.updated_at.isoformat().encode()).hexdigest()

    # Client has cached version - return 304 Not Modified
    if if_none_match == etag:
        return Response(status_code=304)

    # Return response with ETag and Cache-Control headers
    response = JSONResponse(content=TaskResponse.model_validate(task).model_dump())
    response.headers["ETag"] = etag
    response.headers["Cache-Control"] = "private, max-age=60"  # Cache for 60 seconds
    return response
```

### Compression Middleware

```python
from fastapi.middleware.gzip import GZipMiddleware

app = FastAPI()
app.add_middleware(GZipMiddleware, minimum_size=1000)  # Compress responses > 1KB
```

### Request/Response Size Limits

```python
from fastapi import Request, UploadFile, File
from fastapi.exceptions import RequestEntityTooLarge

MAX_REQUEST_SIZE = 10 * 1024 * 1024  # 10 MB

@app.middleware("http")
async def limit_request_size(request: Request, call_next):
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > MAX_REQUEST_SIZE:
        return JSONResponse(
            status_code=413,
            content={"error": {"code": "REQUEST_TOO_LARGE", "message": "Request body too large"}}
        )
    return await call_next(request)

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # Validate file size
    contents = await file.read()
    if len(contents) > 5 * 1024 * 1024:  # 5 MB limit
        raise HTTPException(status_code=413, detail="File too large")

    # Process file...
    return {"filename": file.filename, "size": len(contents)}
```

---

## Documentation Best Practices

### Descriptive Endpoint Summaries

```python
@router.post(
    "/",
    response_model=TaskResponse,
    status_code=201,
    summary="Create a new task",
    description="""
    Create a new task for the authenticated user.

    The task will be created with status 'pending' by default.
    Due dates must be in the future.
    Tags must be lowercase alphanumeric with hyphens only.
    """,
    response_description="The created task with generated ID and timestamps"
)
async def create_task(task: TaskCreate):
    pass
```

### Example Request/Response Bodies

```python
from pydantic import Field

class TaskCreate(BaseModel):
    title: str = Field(..., example="Complete API documentation")
    description: Optional[str] = Field(None, example="Write comprehensive guide for FastAPI REST API design")
    priority: str = Field(..., example="high")
    due_date: Optional[datetime] = Field(None, example="2025-01-20T18:00:00Z")
    tags: List[str] = Field(default_factory=list, example=["documentation", "api", "fastapi"])

# OpenAPI schema will include these examples
```

### Parameter Descriptions

```python
@router.get("/")
async def list_tasks(
    status: Optional[str] = Query(None, description="Filter by task status (pending, in_progress, completed)"),
    priority: Optional[str] = Query(None, description="Filter by priority (low, medium, high, urgent)"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    page: int = Query(1, ge=1, description="Page number (starts at 1)"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page (max 100)")
):
    pass
```

### Multiple Response Documentation

```python
@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    responses={
        200: {
            "description": "Task found and returned",
            "content": {
                "application/json": {
                    "example": {
                        "id": 123,
                        "title": "Complete API documentation",
                        "status": "in_progress"
                    }
                }
            }
        },
        401: {
            "description": "Authentication required",
            "content": {
                "application/json": {
                    "example": {
                        "error": {
                            "code": "UNAUTHORIZED",
                            "message": "Authentication credentials missing or invalid"
                        }
                    }
                }
            }
        },
        404: {
            "description": "Task not found",
            "content": {
                "application/json": {
                    "example": {
                        "error": {
                            "code": "RESOURCE_NOT_FOUND",
                            "message": "Task with ID 123 not found"
                        }
                    }
                }
            }
        }
    }
)
async def get_task(task_id: int):
    pass
```

### Grouping with Tags

```python
# Organize endpoints by domain
tasks_router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])
users_router = APIRouter(prefix="/api/v1/users", tags=["Users"])
auth_router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])

# OpenAPI docs will group endpoints by tags
```

---

## Common Endpoint Patterns

### CRUD Operations

**List Resources:**
```python
@router.get("/", response_model=List[TaskResponse])
async def list_tasks(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Task)
    if status:
        query = query.filter(Task.status == status)

    total = query.count()
    tasks = query.offset((page - 1) * per_page).limit(per_page).all()

    return tasks
```

**Create Resource:**
```python
@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_task = Task(**task.model_dump(), user_id=current_user.id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task
```

**Read Resource:**
```python
@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
```

**Update Resource (Full Replacement):**
```python
@router.put("/{task_id}", response_model=TaskResponse)
async def replace_task(
    task_id: int,
    task_update: TaskCreate,  # All fields required
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Replace all fields
    for field, value in task_update.model_dump().items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task
```

**Update Resource (Partial):**
```python
@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,  # All fields optional
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Update only provided fields
    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task
```

**Delete Resource:**
```python
@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()
    return Response(status_code=204)
```

### Batch Operations

**Bulk Create:**
```python
@router.post("/bulk", response_model=List[TaskResponse], status_code=201)
async def create_tasks_bulk(
    tasks: List[TaskCreate],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if len(tasks) > 100:
        raise HTTPException(status_code=400, detail="Maximum 100 tasks per request")

    new_tasks = [Task(**task.model_dump(), user_id=current_user.id) for task in tasks]
    db.add_all(new_tasks)
    db.commit()

    for task in new_tasks:
        db.refresh(task)

    return new_tasks
```

**Bulk Update:**
```python
class BulkUpdateRequest(BaseModel):
    task_ids: List[int] = Field(..., max_length=100)
    status: str

@router.patch("/bulk", response_model=dict)
async def update_tasks_bulk(
    update: BulkUpdateRequest,
    db: Session = Depends(get_db)
):
    result = db.query(Task).filter(Task.id.in_(update.task_ids)).update(
        {"status": update.status},
        synchronize_session=False
    )
    db.commit()

    return {"updated_count": result}
```

### Search and Filter

```python
@router.get("/search", response_model=List[TaskResponse])
async def search_tasks(
    q: str = Query(..., min_length=3, description="Search query"),
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[int] = None,
    created_after: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    # Build query with filters
    query = db.query(Task)

    # Full-text search (PostgreSQL specific)
    query = query.filter(
        or_(
            Task.title.ilike(f"%{q}%"),
            Task.description.ilike(f"%{q}%")
        )
    )

    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if assigned_to:
        query = query.filter(Task.assigned_to_id == assigned_to)
    if created_after:
        query = query.filter(Task.created_at >= created_after)

    tasks = query.all()
    return tasks
```

### Relationship Management

**Add Related Resource:**
```python
@router.post("/{task_id}/assignees/{user_id}", status_code=201)
async def assign_user_to_task(
    task_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user in task.assignees:
        raise HTTPException(status_code=409, detail="User already assigned")

    task.assignees.append(user)
    db.commit()

    return {"message": "User assigned successfully"}
```

**Remove Related Resource:**
```python
@router.delete("/{task_id}/assignees/{user_id}", status_code=204)
async def unassign_user_from_task(
    task_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user not in task.assignees:
        raise HTTPException(status_code=404, detail="User not assigned to this task")

    task.assignees.remove(user)
    db.commit()

    return Response(status_code=204)
```

### File Upload

```python
import aiofiles
from pathlib import Path

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.post("/upload", response_model=dict)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "application/pdf"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="File type not allowed")

    # Validate file size
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:  # 10 MB
        raise HTTPException(status_code=413, detail="File too large")

    # Save file
    file_path = UPLOAD_DIR / f"{current_user.id}_{file.filename}"
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(contents)

    return {
        "filename": file.filename,
        "size": len(contents),
        "content_type": file.content_type,
        "url": f"/uploads/{file_path.name}"
    }
```

### Health Check

```python
@router.get("/health", tags=["Health"])
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint for monitoring"""
    try:
        # Check database connection
        db.execute("SELECT 1")
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"

    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {
            "database": db_status
        }
    }
```

---

## Security Considerations

### Input Validation and Sanitization

```python
import html
from pydantic import field_validator

class TaskCreate(BaseModel):
    title: str
    description: Optional[str]

    @field_validator("title", "description")
    @classmethod
    def sanitize_html(cls, v: Optional[str]) -> Optional[str]:
        """Escape HTML to prevent XSS attacks"""
        if v is None:
            return None
        return html.escape(v)

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        # Remove control characters
        v = "".join(char for char in v if char.isprintable())

        # Limit length
        if len(v) > 200:
            raise ValueError("Title too long")

        return v.strip()
```

### SQL Injection Prevention

```python
# ✅ Safe: Using ORM (parameterized queries)
@router.get("/search")
async def search_tasks(search: str, db: Session = Depends(get_db)):
    tasks = db.query(Task).filter(Task.title.ilike(f"%{search}%")).all()
    return tasks

# ✅ Safe: Using SQLAlchemy text() with bound parameters
from sqlalchemy import text

@router.get("/search")
async def search_tasks(search: str, db: Session = Depends(get_db)):
    query = text("SELECT * FROM tasks WHERE title ILIKE :search")
    result = db.execute(query, {"search": f"%{search}%"})
    return result.fetchall()

# ❌ UNSAFE: String interpolation (SQL injection vulnerability)
@router.get("/search")
async def search_tasks(search: str, db: Session = Depends(get_db)):
    query = f"SELECT * FROM tasks WHERE title ILIKE '%{search}%'"  # NEVER DO THIS!
    result = db.execute(query)
    return result.fetchall()
```

### CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Development (permissive)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Production (restrictive)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://studyflow.com", "https://app.studyflow.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600  # Cache preflight requests for 1 hour
)
```

### CSRF Protection

```python
from fastapi import Cookie, Header

def verify_csrf_token(
    csrf_token: str = Header(..., alias="X-CSRF-Token"),
    csrf_cookie: str = Cookie(..., alias="csrf_token")
):
    """Verify CSRF token matches cookie"""
    if csrf_token != csrf_cookie:
        raise HTTPException(status_code=403, detail="CSRF token mismatch")
    return csrf_token

@router.post("/", dependencies=[Depends(verify_csrf_token)])
async def create_task(task: TaskCreate):
    """Protected against CSRF attacks"""
    pass
```

### Secrets Management

```python
# ❌ NEVER hardcode secrets
SECRET_KEY = "my-secret-key-12345"

# ✅ Use environment variables
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    secret_key: str
    database_url: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env"

settings = Settings()

# Access as: settings.secret_key
```

### Password Security

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

# Usage
@router.post("/register")
async def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    # Hash password before storing
    hashed_password = hash_password(user.password)
    new_user = User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name
    )
    db.add(new_user)
    db.commit()

    # Never return hashed_password in response!
    return UserResponse.model_validate(new_user)
```

---

## Common Pitfalls to Avoid

### ❌ Using GET for State-Changing Operations

```python
# ❌ WRONG: State change with GET
@router.get("/tasks/{task_id}/complete")
async def complete_task(task_id: int):
    # Modifies database state - should be POST/PATCH!
    pass

# ✅ CORRECT: State change with POST/PATCH
@router.post("/tasks/{task_id}/complete")
async def complete_task(task_id: int):
    pass
```

### ❌ Inconsistent Response Formats

```python
# ❌ WRONG: Different formats across endpoints
@router.get("/tasks")
async def list_tasks():
    return {"items": [...]}  # Wrapped

@router.get("/users")
async def list_users():
    return [...]  # Unwrapped - inconsistent!

# ✅ CORRECT: Consistent format
@router.get("/tasks")
async def list_tasks():
    return {"data": [...], "meta": {...}}

@router.get("/users")
async def list_users():
    return {"data": [...], "meta": {...}}
```

### ❌ Missing Input Validation

```python
# ❌ WRONG: No validation
@router.post("/tasks")
async def create_task(title: str, priority: str):
    # What if title is empty? priority is invalid?
    pass

# ✅ CORRECT: Pydantic validation
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    priority: str = Field(..., pattern="^(low|medium|high|urgent)$")

@router.post("/tasks")
async def create_task(task: TaskCreate):
    pass
```

### ❌ Exposing Internal Implementation Details

```python
# ❌ WRONG: Exposing database errors
@router.get("/{task_id}")
async def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    return task  # If exception occurs, stack trace exposed!

# ✅ CORRECT: Graceful error handling
@router.get("/{task_id}")
async def get_task(task_id: int, db: Session = Depends(get_db)):
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        return task
    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database error occurred"  # Generic message
        )
```

### ❌ Poor Error Messages

```python
# ❌ WRONG: Vague error messages
raise HTTPException(status_code=400, detail="Invalid data")

# ✅ CORRECT: Actionable error messages
raise HTTPException(
    status_code=422,
    detail={
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Invalid input data",
            "details": [
                {"field": "email", "message": "Email format is invalid. Expected: user@example.com"}
            ]
        }
    }
)
```

### ❌ Missing Rate Limiting on Authentication

```python
# ❌ WRONG: No rate limiting
@router.post("/auth/login")
async def login(credentials: LoginRequest):
    # Vulnerable to brute force attacks!
    pass

# ✅ CORRECT: Rate limited
from slowapi import Limiter

@router.post("/auth/login")
@limiter.limit("5/minute")
async def login(request: Request, credentials: LoginRequest):
    # Maximum 5 attempts per minute
    pass
```

### ❌ Not Using Proper HTTP Status Codes

```python
# ❌ WRONG: Always returning 200
@router.post("/tasks")
async def create_task(task: TaskCreate):
    new_task = create_task_in_db(task)
    return {"status": "success", "data": new_task}  # Should be 201!

@router.delete("/{task_id}")
async def delete_task(task_id: int):
    delete_from_db(task_id)
    return {"status": "deleted"}  # Should be 204!

# ✅ CORRECT: Appropriate status codes
@router.post("/tasks", status_code=201)
async def create_task(task: TaskCreate):
    return create_task_in_db(task)

@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: int):
    delete_from_db(task_id)
```

### ❌ Blocking Operations in Async Handlers

```python
# ❌ WRONG: Blocking I/O in async function
@router.get("/tasks")
async def list_tasks():
    db = SessionLocal()  # Synchronous session!
    tasks = db.query(Task).all()  # Blocks event loop
    return tasks

# ✅ CORRECT: Async all the way
@router.get("/tasks")
async def list_tasks(db: AsyncSession = Depends(get_async_db)):
    result = await db.execute(select(Task))
    tasks = result.scalars().all()
    return tasks
```

---

## Decision Trees

### Which HTTP Method Should I Use?

```
What are you trying to do?

├─ Retrieve data without side effects
│  └─ Use GET
│
├─ Create a new resource
│  ├─ Is the resource location known beforehand?
│  │  ├─ Yes → Use PUT (idempotent creation)
│  │  └─ No → Use POST (server generates ID/location)
│  └─ Is this a non-resource operation (e.g., search, action)?
│     └─ Use POST
│
├─ Replace an entire resource
│  └─ Use PUT (send all fields, idempotent)
│
├─ Update part of a resource
│  ├─ Should it be idempotent?
│  │  ├─ Yes → Design PATCH to be idempotent
│  │  └─ No → Use PATCH (typically partial updates)
│  └─ Or use POST for complex updates
│
└─ Remove a resource
   └─ Use DELETE (idempotent)
```

### What Status Code Should I Return?

```
Did the operation succeed?

├─ YES
│  ├─ Did we create a resource?
│  │  └─ 201 Created (include Location header with resource URL)
│  │
│  ├─ Is there response data to return?
│  │  ├─ Yes → 200 OK
│  │  └─ No → 204 No Content
│  │
│  └─ Was it a redirect?
│     ├─ Permanent → 301 Moved Permanently
│     └─ Temporary → 302 Found / 307 Temporary Redirect
│
└─ NO
   ├─ Is it the client's fault?
   │  ├─ Malformed request syntax?
   │  │  └─ 400 Bad Request
   │  │
   │  ├─ Authentication required or failed?
   │  │  └─ 401 Unauthorized
   │  │
   │  ├─ Authenticated but not authorized?
   │  │  └─ 403 Forbidden
   │  │
   │  ├─ Resource not found?
   │  │  └─ 404 Not Found
   │  │
   │  ├─ HTTP method not allowed?
   │  │  └─ 405 Method Not Allowed
   │  │
   │  ├─ Resource conflict (duplicate, version mismatch)?
   │  │  └─ 409 Conflict
   │  │
   │  ├─ Request payload too large?
   │  │  └─ 413 Payload Too Large
   │  │
   │  ├─ Validation failed (well-formed but invalid)?
   │  │  └─ 422 Unprocessable Entity
   │  │
   │  └─ Rate limit exceeded?
   │     └─ 429 Too Many Requests
   │
   └─ Is it the server's fault?
      ├─ Generic server error?
      │  └─ 500 Internal Server Error
      │
      ├─ Feature not implemented?
      │  └─ 501 Not Implemented
      │
      └─ Server temporarily unavailable?
         └─ 503 Service Unavailable
```

### Should I Use Offset or Cursor Pagination?

```
What type of pagination do you need?

├─ User needs to jump to specific pages (e.g., page 5 of 20)?
│  └─ Use OFFSET pagination
│     Pros: Simple, UI-friendly, can jump to any page
│     Cons: Slow with large offsets, inconsistent during concurrent writes
│
├─ Infinite scroll or "load more" pattern?
│  └─ Use CURSOR pagination
│     Pros: Fast, consistent, handles concurrent writes well
│     Cons: Can't jump to arbitrary pages, requires indexed cursor field
│
├─ High-volume real-time data (feeds, logs)?
│  └─ Use CURSOR pagination
│
└─ Simple admin interface with low traffic?
   └─ Use OFFSET pagination (simpler to implement)
```

### Should I Embed Related Resources or Use IDs?

```
Should I include related resource data?

├─ Is this a list endpoint (GET /tasks)?
│  └─ Use ID references only (minimize payload size)
│     Example: {"id": 1, "user_id": 5, "comment_count": 3}
│
├─ Is this a detail endpoint (GET /tasks/123)?
│  ├─ Is the related data frequently needed?
│  │  ├─ Yes → Embed full resource
│  │  │  Example: {"id": 1, "user": {"id": 5, "name": "John"}}
│  │  └─ No → Use ID reference
│  │
│  └─ Would embedding cause circular references?
│     └─ Use ID reference or selective embedding
│
└─ Is payload size a concern?
   └─ Use ID references + separate endpoint for details
```

---

## Complete Examples

### Example 1: Simple CRUD Endpoint (Task Resource)

```python
# app/schemas/task.py
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    priority: str = Field(..., pattern="^(low|medium|high|urgent)$")

class TaskCreate(TaskBase):
    due_date: Optional[datetime] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Optional[str] = Field(None, pattern="^(low|medium|high|urgent)$")
    status: Optional[str] = None
    due_date: Optional[datetime] = None

class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    user_id: int

# app/routers/tasks.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.dependencies import get_db, get_current_user
from app.models import Task, User
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])

@router.get("/", response_model=List[TaskResponse])
async def list_tasks(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all tasks for the current user"""
    tasks = db.query(Task).filter(Task.user_id == current_user.id).offset(skip).limit(limit).all()
    return tasks

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new task"""
    new_task = Task(**task.model_dump(), user_id=current_user.id, status="pending")
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific task by ID"""
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a task (partial update)"""
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a task"""
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()
```

### Example 2: List Endpoint with Pagination and Filtering

```python
from fastapi import Query
from typing import Optional
from enum import Enum

class SortField(str, Enum):
    created_at = "created_at"
    updated_at = "updated_at"
    due_date = "due_date"
    priority = "priority"

class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"

@router.get("/", response_model=dict)
async def list_tasks(
    # Pagination
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),

    # Filtering
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    search: Optional[str] = Query(None, min_length=3, description="Search in title and description"),
    created_after: Optional[datetime] = Query(None, description="Filter tasks created after date"),
    due_before: Optional[datetime] = Query(None, description="Filter tasks due before date"),

    # Sorting
    sort_by: SortField = Query(SortField.created_at, description="Field to sort by"),
    sort_order: SortOrder = Query(SortOrder.desc, description="Sort order"),

    # Dependencies
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List tasks with advanced filtering, sorting, and pagination.

    - **page**: Page number (starts at 1)
    - **per_page**: Items per page (max 100)
    - **status**: Filter by status (pending, in_progress, completed)
    - **priority**: Filter by priority (low, medium, high, urgent)
    - **search**: Search in title and description (min 3 characters)
    - **created_after**: ISO 8601 datetime
    - **due_before**: ISO 8601 datetime
    - **sort_by**: Field to sort by
    - **sort_order**: asc or desc
    """
    # Base query
    query = db.query(Task).filter(Task.user_id == current_user.id)

    # Apply filters
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if search:
        search_filter = or_(
            Task.title.ilike(f"%{search}%"),
            Task.description.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    if created_after:
        query = query.filter(Task.created_at >= created_after)
    if due_before:
        query = query.filter(Task.due_date <= due_before)

    # Apply sorting
    sort_column = getattr(Task, sort_by.value)
    if sort_order == SortOrder.desc:
        sort_column = sort_column.desc()
    query = query.order_by(sort_column)

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * per_page
    tasks = query.offset(offset).limit(per_page).all()

    # Calculate total pages
    total_pages = (total + per_page - 1) // per_page

    return {
        "data": [TaskResponse.model_validate(task) for task in tasks],
        "meta": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages
        },
        "links": {
            "self": f"/api/v1/tasks?page={page}&per_page={per_page}",
            "first": f"/api/v1/tasks?page=1&per_page={per_page}",
            "last": f"/api/v1/tasks?page={total_pages}&per_page={per_page}",
            "next": f"/api/v1/tasks?page={page + 1}&per_page={per_page}" if page < total_pages else None,
            "prev": f"/api/v1/tasks?page={page - 1}&per_page={per_page}" if page > 1 else None
        }
    }
```

### Example 3: Nested Resource Endpoint (Task Comments)

```python
# app/schemas/comment.py
class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)

class CommentCreate(CommentBase):
    pass

class CommentResponse(CommentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    user_id: int
    created_at: datetime
    user: UserResponse  # Embedded user details

# app/routers/tasks.py
@router.get("/{task_id}/comments", response_model=List[CommentResponse])
async def list_task_comments(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all comments for a specific task"""
    # Verify task exists and user has access
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Get comments with eager loading of user
    comments = db.query(Comment).filter(Comment.task_id == task_id).options(
        selectinload(Comment.user)
    ).all()

    return comments

@router.post("/{task_id}/comments", response_model=CommentResponse, status_code=201)
async def create_task_comment(
    task_id: int,
    comment: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a comment on a task"""
    # Verify task exists
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Create comment
    new_comment = Comment(
        **comment.model_dump(),
        task_id=task_id,
        user_id=current_user.id
    )
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    # Load user relationship for response
    db.refresh(new_comment, ["user"])

    return new_comment

@router.delete("/{task_id}/comments/{comment_id}", status_code=204)
async def delete_task_comment(
    task_id: int,
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a comment (only comment author or task owner can delete)"""
    comment = db.query(Comment).filter(
        Comment.id == comment_id,
        Comment.task_id == task_id
    ).first()

    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")

    # Authorization: Only comment author or task owner can delete
    task = db.query(Task).filter(Task.id == task_id).first()
    if comment.user_id != current_user.id and task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this comment")

    db.delete(comment)
    db.commit()
```

### Example 4: Search and Filter Endpoint with Pagination

```python
@router.get("/search", response_model=dict)
async def search_tasks(
    q: str = Query(..., min_length=3, description="Search query"),
    status: Optional[List[str]] = Query(None, description="Filter by status (multiple allowed)"),
    priority: Optional[List[str]] = Query(None, description="Filter by priority (multiple allowed)"),
    tags: Optional[List[str]] = Query(None, description="Filter by tags (multiple allowed)"),
    assigned_to_me: bool = Query(False, description="Show only tasks assigned to me"),
    overdue_only: bool = Query(False, description="Show only overdue tasks"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Advanced search endpoint with multiple filters.

    Supports:
    - Full-text search in title and description
    - Multiple status filters (OR condition)
    - Multiple priority filters (OR condition)
    - Tag filtering (AND condition - task must have all specified tags)
    - Assignment filtering
    - Overdue task filtering
    """
    # Base query
    query = db.query(Task)

    # Search in title and description
    search_filter = or_(
        Task.title.ilike(f"%{q}%"),
        Task.description.ilike(f"%{q}%")
    )
    query = query.filter(search_filter)

    # Status filter (OR)
    if status:
        query = query.filter(Task.status.in_(status))

    # Priority filter (OR)
    if priority:
        query = query.filter(Task.priority.in_(priority))

    # Tags filter (AND - task must have all specified tags)
    if tags:
        for tag in tags:
            query = query.filter(Task.tags.contains([tag]))

    # Assigned to me
    if assigned_to_me:
        query = query.filter(Task.assignees.any(User.id == current_user.id))

    # Overdue only
    if overdue_only:
        now = datetime.utcnow()
        query = query.filter(
            Task.due_date < now,
            Task.status != "completed"
        )

    # Get total count
    total = query.count()

    # Pagination
    offset = (page - 1) * per_page
    tasks = query.offset(offset).limit(per_page).all()

    total_pages = (total + per_page - 1) // per_page

    return {
        "data": [TaskResponse.model_validate(task) for task in tasks],
        "meta": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
            "query": q,
            "filters": {
                "status": status,
                "priority": priority,
                "tags": tags,
                "assigned_to_me": assigned_to_me,
                "overdue_only": overdue_only
            }
        }
    }
```

### Example 5: File Upload Endpoint

```python
from pathlib import Path
import aiofiles
import uuid

UPLOAD_DIR = Path("uploads/tasks")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".doc", ".docx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

@router.post("/{task_id}/attachments", response_model=dict, status_code=201)
async def upload_task_attachment(
    task_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Upload an attachment for a task.

    Allowed file types: PDF, PNG, JPG, DOC, DOCX
    Maximum file size: 10 MB
    """
    # Verify task exists and user owns it
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Read file contents
    contents = await file.read()

    # Validate file size
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE / (1024 * 1024)} MB"
        )

    # Generate unique filename
    file_id = str(uuid.uuid4())
    safe_filename = f"{file_id}{file_ext}"
    file_path = UPLOAD_DIR / safe_filename

    # Save file
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(contents)

    # Create database record (assuming TaskAttachment model exists)
    attachment = TaskAttachment(
        task_id=task_id,
        filename=file.filename,
        file_path=str(file_path),
        file_size=len(contents),
        content_type=file.content_type,
        uploaded_by=current_user.id
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)

    return {
        "id": attachment.id,
        "filename": file.filename,
        "file_size": len(contents),
        "content_type": file.content_type,
        "url": f"/api/v1/tasks/{task_id}/attachments/{attachment.id}",
        "uploaded_at": attachment.created_at.isoformat()
    }

@router.get("/{task_id}/attachments/{attachment_id}")
async def download_task_attachment(
    task_id: int,
    attachment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Download a task attachment"""
    from fastapi.responses import FileResponse

    # Verify task access
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Get attachment
    attachment = db.query(TaskAttachment).filter(
        TaskAttachment.id == attachment_id,
        TaskAttachment.task_id == task_id
    ).first()

    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")

    # Verify file exists
    file_path = Path(attachment.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on server")

    return FileResponse(
        path=file_path,
        filename=attachment.filename,
        media_type=attachment.content_type
    )
```

### Example 6: Protected Endpoint with Authentication

```python
from typing import Annotated

@router.get("/me/tasks", response_model=List[TaskResponse])
async def get_my_tasks(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):
    """
    Get all tasks for the authenticated user.

    Requires: Valid JWT token in Authorization header
    Returns: 401 if token is missing or invalid
    """
    tasks = db.query(Task).filter(Task.user_id == current_user.id).all()
    return tasks
```

### Example 7: Protected Endpoint with Role/Permission

```python
from app.dependencies import require_role, require_permission

@router.delete("/{task_id}")
async def delete_any_task(
    task_id: int,
    current_user: Annotated[User, Depends(require_role(["admin", "instructor"]))],
    db: Session = Depends(get_db)
):
    """
    Delete any task (admin/instructor only).

    Requires:
    - Valid JWT token
    - User must have 'admin' or 'instructor' role

    Returns:
    - 401 if not authenticated
    - 403 if user doesn't have required role
    - 404 if task not found
    - 204 if deleted successfully
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return Response(status_code=204)

@router.post("/{task_id}/publish")
async def publish_task(
    task_id: int,
    current_user: Annotated[User, Depends(require_permission("tasks:publish"))],
    db: Session = Depends(get_db)
):
    """
    Publish a task (requires tasks:publish permission).

    Requires:
    - Valid JWT token
    - User must have 'tasks:publish' permission
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = "published"
    db.commit()

    return {"message": "Task published successfully"}
```

### Example 8: Background Task Endpoint

```python
from fastapi import BackgroundTasks
import asyncio

async def send_task_reminder_email(user_email: str, task_title: str, due_date: datetime):
    """Background task: Send email reminder"""
    await asyncio.sleep(2)  # Simulate email sending
    print(f"Reminder email sent to {user_email} for task: {task_title}")
    # In production: Use actual email service (SendGrid, AWS SES, etc.)

async def update_task_statistics(task_id: int, db: Session):
    """Background task: Update aggregated statistics"""
    await asyncio.sleep(1)  # Simulate processing
    # Update task completion statistics, user metrics, etc.
    print(f"Statistics updated for task {task_id}")

@router.post("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mark a task as completed.

    This endpoint:
    1. Updates the task status immediately
    2. Sends a completion notification email in the background
    3. Updates user statistics in the background

    The response is returned immediately without waiting for background tasks.
    """
    # Get task
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task.status == "completed":
        raise HTTPException(status_code=400, detail="Task already completed")

    # Update task status (synchronous)
    task.status = "completed"
    task.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(task)

    # Schedule background tasks (don't block response)
    background_tasks.add_task(
        send_task_reminder_email,
        current_user.email,
        task.title,
        task.due_date
    )

    background_tasks.add_task(
        update_task_statistics,
        task_id,
        db
    )

    # Return immediately
    return task
```

---

## Summary

This guide provides a comprehensive reference for designing and implementing production-grade REST APIs with FastAPI. Key takeaways:

1. **Follow REST conventions**: Use plural nouns, appropriate HTTP methods, and meaningful status codes
2. **Validate all inputs**: Use Pydantic models with custom validators
3. **Handle errors gracefully**: Provide consistent, actionable error messages
4. **Secure your endpoints**: Implement authentication, authorization, rate limiting, and input sanitization
5. **Optimize performance**: Use async handlers, prevent N+1 queries, implement caching
6. **Document thoroughly**: Use OpenAPI metadata, examples, and descriptions
7. **Design schemas carefully**: Separate request/response models, handle nested resources appropriately
8. **Think about scale**: Use pagination, filtering, and sorting from the start

For any new API endpoint, ask:
- Which HTTP method?
- What status codes?
- What authentication/authorization?
- What validation rules?
- What error scenarios?
- How will it scale?
- Is it properly documented?

Following these patterns will result in consistent, maintainable, and user-friendly APIs.
