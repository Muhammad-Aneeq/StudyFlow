# Courses API Contracts

## Overview

The Courses API handles CRUD operations for courses/subjects. All endpoints require authentication via JWT token in HTTP-only cookies. Courses are scoped to the authenticated user—each user maintains their own course list.

---

## Endpoint: GET `/api/v1/courses`

**Description**: Retrieve all courses for the authenticated user.

**Request**:

Headers:
```
Authorization: Bearer <access_token>
(or automatic via HTTP-only cookie)
Content-Type: application/json
```

Query Parameters (all optional):
```
GET /api/v1/courses?page=1&per_page=50&sort_by=name
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | integer | 1 | Pagination page number (starts at 1) |
| `per_page` | integer | 50 | Results per page (min: 5, max: 100) |
| `sort_by` | string | "name" | Sort field: `name`, `created_at`, or `task_count` |

**Response** (200 OK):

Body (JSON):
```json
{
  "data": [
    {
      "id": "course_123abc",
      "user_id": "user_456def",
      "name": "Computer Science 101",
      "color": "#FF6B6B",
      "description": "Introduction to programming and algorithms",
      "created_at": "2025-12-15T10:00:00Z",
      "updated_at": "2025-12-15T10:00:00Z",
      "task_count": 5
    },
    {
      "id": "course_456def",
      "user_id": "user_456def",
      "name": "Calculus II",
      "color": "#4ECDC4",
      "description": "Integration, series, and differential equations",
      "created_at": "2025-12-14T14:30:00Z",
      "updated_at": "2025-12-14T14:30:00Z",
      "task_count": 3
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_items": 2,
    "total_pages": 1,
    "has_next": false,
    "has_previous": false
  }
}
```

**Error Responses**:

401 Unauthorized:
```json
{
  "detail": "Not authenticated. Please log in."
}
```

---

## Endpoint: POST `/api/v1/courses`

**Description**: Create a new course for the authenticated user.

**Request**:

Headers:
```
Authorization: Bearer <access_token>
(or automatic via HTTP-only cookie)
Content-Type: application/json
```

Body (JSON):
```json
{
  "name": "Computer Science 101",
  "color": "#FF6B6B",
  "description": "Introduction to programming and algorithms"
}
```

**Request Validation**:
- `name`: Required, string, 1-100 characters, unique per user
- `color`: Optional, hex color code format (#RRGGBB), default: auto-assigned from palette
- `description`: Optional, string, 0-500 characters

**Predefined Color Palette** (if not specified):
```
#FF6B6B (Red)
#4ECDC4 (Teal)
#45B7D1 (Blue)
#FFA07A (Salmon)
#98D8C8 (Mint)
#F7DC6F (Yellow)
#BB8FCE (Purple)
#85C1E2 (Sky Blue)
```

**Response** (201 Created):

Body (JSON):
```json
{
  "id": "course_789xyz",
  "user_id": "user_456def",
  "name": "Computer Science 101",
  "color": "#FF6B6B",
  "description": "Introduction to programming and algorithms",
  "created_at": "2025-12-16T14:30:00Z",
  "updated_at": "2025-12-16T14:30:00Z",
  "task_count": 0
}
```

**Error Responses**:

400 Bad Request (Validation Error):
```json
{
  "detail": "Course name is required and must be 1-100 characters"
}
```

400 Bad Request (Invalid Color):
```json
{
  "detail": "Color must be in hex format (#RRGGBB) with valid RGB values"
}
```

401 Unauthorized:
```json
{
  "detail": "Not authenticated. Please log in."
}
```

409 Conflict (Duplicate Name):
```json
{
  "detail": "Course with this name already exists. Please use a different name."
}
```

---

## Endpoint: GET `/api/v1/courses/{id}`

**Description**: Retrieve a single course by ID with metadata.

**Request**:

Headers:
```
Authorization: Bearer <access_token>
(or automatic via HTTP-only cookie)
```

Path Parameters:
```
GET /api/v1/courses/course_123abc
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | string | Course ID |

**Response** (200 OK):

Body (JSON):
```json
{
  "id": "course_123abc",
  "user_id": "user_456def",
  "name": "Computer Science 101",
  "color": "#FF6B6B",
  "description": "Introduction to programming and algorithms",
  "created_at": "2025-12-15T10:00:00Z",
  "updated_at": "2025-12-15T10:00:00Z",
  "task_count": 5,
  "stats": {
    "total_tasks": 5,
    "completed_tasks": 2,
    "pending_tasks": 3,
    "overdue_count": 0,
    "total_estimated_hours": 12.5
  }
}
```

**Error Responses**:

401 Unauthorized:
```json
{
  "detail": "Not authenticated. Please log in."
}
```

403 Forbidden:
```json
{
  "detail": "You do not have permission to access this course"
}
```

404 Not Found:
```json
{
  "detail": "Course not found"
}
```

---

## Endpoint: PATCH `/api/v1/courses/{id}`

**Description**: Update an existing course. Only the course owner can modify it.

**Request**:

Headers:
```
Authorization: Bearer <access_token>
(or automatic via HTTP-only cookie)
Content-Type: application/json
```

Path Parameters:
```
PATCH /api/v1/courses/course_123abc
```

Body (JSON - all fields optional):
```json
{
  "name": "Computer Science 101 - Advanced",
  "color": "#4ECDC4",
  "description": "Advanced programming topics and design patterns"
}
```

**Request Validation**:
- At least one field must be provided
- Same validation rules apply as POST endpoint
- Name uniqueness enforced per user

**Response** (200 OK):

Body (JSON):
```json
{
  "id": "course_123abc",
  "user_id": "user_456def",
  "name": "Computer Science 101 - Advanced",
  "color": "#4ECDC4",
  "description": "Advanced programming topics and design patterns",
  "created_at": "2025-12-15T10:00:00Z",
  "updated_at": "2025-12-16T14:35:00Z",
  "task_count": 5
}
```

**Error Responses**:

400 Bad Request (No Fields Provided):
```json
{
  "detail": "At least one field must be provided for update"
}
```

401 Unauthorized:
```json
{
  "detail": "Not authenticated. Please log in."
}
```

403 Forbidden:
```json
{
  "detail": "You do not have permission to modify this course"
}
```

404 Not Found:
```json
{
  "detail": "Course not found"
}
```

409 Conflict (Duplicate Name):
```json
{
  "detail": "A course with this name already exists"
}
```

---

## Endpoint: DELETE `/api/v1/courses/{id}`

**Description**: Delete a course. Associated tasks can be optionally reassigned or deleted.

**Request**:

Headers:
```
Authorization: Bearer <access_token>
(or automatic via HTTP-only cookie)
Content-Type: application/json
```

Path Parameters:
```
DELETE /api/v1/courses/course_123abc
```

Query Parameters (optional):
```
DELETE /api/v1/courses/course_123abc?cascade=false
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cascade` | boolean | false | If true, delete all associated tasks. If false, return error if tasks exist (prevents data loss) |

**Response** (204 No Content or 409 Conflict):

**Success Case** (no associated tasks or cascade=true):

Headers:
```
Content-Length: 0
```

Body: Empty

**Conflict Case** (cascade=false and tasks exist):

Status: 409 Conflict

Body (JSON):
```json
{
  "detail": "Cannot delete course with existing tasks. Either delete tasks first or use ?cascade=true",
  "task_count": 5,
  "option_1": "DELETE /api/v1/courses/course_123abc?cascade=true (deletes 5 tasks)",
  "option_2": "Use PATCH to reassign tasks to another course (future feature)"
}
```

**Error Responses**:

401 Unauthorized:
```json
{
  "detail": "Not authenticated. Please log in."
}
```

403 Forbidden:
```json
{
  "detail": "You do not have permission to delete this course"
}
```

404 Not Found:
```json
{
  "detail": "Course not found"
}
```

---

## Endpoint: GET `/api/v1/courses/{id}/tasks`

**Description**: Retrieve all tasks for a specific course.

**Request**:

Headers:
```
Authorization: Bearer <access_token>
(or automatic via HTTP-only cookie)
```

Path Parameters:
```
GET /api/v1/courses/course_123abc/tasks?completed=false&sort_by=-due_date&page=1&per_page=20
```

Query Parameters (all optional):
```
Same as GET /api/v1/tasks (course_id is fixed by path parameter)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `completed` | boolean | null | Filter by completion status |
| `sort_by` | string | "-due_date" | Sort field (due_date, created_at, priority, title) |
| `page` | integer | 1 | Pagination page number |
| `per_page` | integer | 20 | Results per page |

**Response** (200 OK):

Body (JSON):
```json
{
  "data": [
    {
      "id": "task_123abc",
      "user_id": "user_456def",
      "course_id": "course_123abc",
      "title": "Assignment 1",
      "description": "Complete programming exercise",
      "due_date": "2025-12-20T23:59:59Z",
      "priority": "high",
      "estimated_time_minutes": 120,
      "completed": false,
      "completed_at": null,
      "created_at": "2025-12-16T10:00:00Z",
      "updated_at": "2025-12-16T10:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total_items": 5,
    "total_pages": 1,
    "has_next": false,
    "has_previous": false
  },
  "meta": {
    "total_completed": 2,
    "total_pending": 3,
    "overdue_count": 0,
    "course_name": "Computer Science 101",
    "total_estimated_hours": 12.5
  }
}
```

**Error Responses**:

401 Unauthorized:
```json
{
  "detail": "Not authenticated. Please log in."
}
```

403 Forbidden:
```json
{
  "detail": "You do not have permission to access this course"
}
```

404 Not Found:
```json
{
  "detail": "Course not found"
}
```

---

## Data Schema: Course Object

```typescript
interface Course {
  id: string;                      // Unique course identifier
  user_id: string;                 // Owner's user ID
  name: string;                    // Course name (1-100 characters, unique per user)
  color: string;                   // Hex color code for UI (#RRGGBB)
  description: string | null;      // Optional course description (0-500 characters)
  created_at: string;              // ISO 8601 timestamp when course created
  updated_at: string;              // ISO 8601 timestamp when course last modified
  task_count: number;              // Number of tasks in this course (computed field)
}

interface CourseStats {
  total_tasks: number;             // Total tasks in course
  completed_tasks: number;         // Completed tasks count
  pending_tasks: number;           // Pending tasks count
  overdue_count: number;           // Tasks past due date
  total_estimated_hours: number;   // Sum of estimated_time_minutes / 60
}
```

---

## Authorization & Data Isolation

### Access Control
- User can ONLY see/edit/delete courses where `user_id` matches authenticated user
- Attempting to access another user's course returns 403 Forbidden
- Attempting to access without auth token returns 401 Unauthorized

### Cascading Operations
- **Deleting a course** with `cascade=true` deletes all associated tasks
- **Soft deletes** (future): Courses can be archived instead of permanently deleted
- **Task reassignment** (future): Reassign tasks to another course instead of deletion

---

## Performance Requirements

- **List courses**: <50ms p95 latency (typically <5 courses per user)
- **Single course fetch**: <50ms p95 latency
- **Course stats calculation**: <100ms p95 latency
- **Create/Update**: <50ms p95 latency
- **Delete**: <100ms p95 latency (if cascade=true, depends on task count)

---

## Database Indexes

```sql
CREATE INDEX idx_course_user_id ON courses(user_id);
CREATE INDEX idx_course_user_name ON courses(user_id, name);
CREATE INDEX idx_task_course_id ON tasks(course_id);
```

---

## Implementation Notes

### Backend (FastAPI)
- Use SQLModel ORM with relationship loading (`relationship()` for tasks)
- Implement `task_count` as computed property (not stored in DB)
- Implement `stats` with SQL aggregation for performance
- Use database transactions for cascade deletes
- Implement soft deletes if audit trail required (future phase)

### Frontend (Next.js)
- Cache course list in Zustand global state
- Update course list immediately on create/update/delete (optimistic updates)
- Show course selector when creating/editing tasks
- Display course color coding in task list and dashboard
- Implement color picker component for course color selection

### Color Selection
- Provide predefined palette for user selection
- Allow custom hex input for advanced users
- Validate hex format on client and server
- Display accessible contrast ratio (WCAG 2.1 compliance)

### Testing
- Test cascading deletes with multiple associated tasks
- Test duplicate name prevention
- Test authorization (attempt to access other user's courses)
- Test pagination with many courses
- Test stats calculation accuracy
- Test color validation (invalid formats, edge cases)
- Test course name length boundaries (1 char, 100 chars, >100 chars)
- Test concurrent course creation
