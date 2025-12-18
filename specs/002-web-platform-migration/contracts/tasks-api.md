# Tasks API Contract

**Base URL:** `/api/v1/tasks`

**Authentication:** All endpoints require JWT Bearer token in `Authorization` header

## Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List tasks with filtering and pagination |
| POST | `/` | Create a new task |
| GET | `/{task_id}` | Get a single task |
| PATCH | `/{task_id}` | Update a task (partial) |
| DELETE | `/{task_id}` | Delete a task |
| POST | `/{task_id}/complete` | Mark task as complete |

## Authorization

All endpoints enforce row-level security:
- Tasks are filtered by user_id matching the authenticated user
- Users can only view, create, update, or delete their own tasks
- Attempting to access another users task returns 404

## Data Models

### TaskResponse
- id (UUID)
- user_id (UUID)
- course_id (UUID, nullable)
- title (string, 1-200 chars)
- description (string, max 2000 chars, nullable)
- due_date (datetime, nullable)
- priority (enum: LOW/MEDIUM/HIGH)
- estimated_minutes (integer > 0, nullable)
- importance (integer 1-5, nullable)
- completed (boolean)
- created_at (datetime)
- updated_at (datetime)
- course (CourseInfo, nullable)

See full endpoint details in implementation.
