# Activity Stream API Contract

## Overview

The Activity Stream API provides a comprehensive event log of all platform activities, giving users full transparency into:
- Task operations (create, update, complete, delete)
- AI agent actions (Strategist analysis, Timekeeper scheduling)
- System notifications (deadline reminders, overdue alerts)

**Base URL:** `/api/v1/activity`

**Authentication:** All endpoints require JWT Bearer token authentication.

---

## Endpoints

### GET /api/v1/activity

Get recent activity stream entries for the authenticated user.

**Authorization:** Required (JWT Bearer token)

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `limit` | integer | No | 50 | Maximum number of entries to return (1-100) |
| `offset` | integer | No | 0 | Number of entries to skip for pagination |
| `event_types` | string[] | No | null | Filter by event types (can specify multiple) |
| `days` | integer | No | 7 | Number of days to look back (0 = all time) |

**Event Types:**
- `task_created` - Task was created
- `task_updated` - Task was updated
- `task_completed` - Task was marked complete
- `task_deleted` - Task was deleted
- `strategist_analysis` - AI Strategist analyzed tasks
- `timekeeper_schedule` - AI Timekeeper generated schedule
- `deadline_reminder` - System sent deadline reminder
- `overdue_alert` - System sent overdue alert

**Response:** `200 OK`

```json
{
  "entries": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "user_id": "123e4567-e89b-12d3-a456-426614174001",
      "task_id": "123e4567-e89b-12d3-a456-426614174002",
      "event_type": "task_created",
      "description": "Created task: Complete Python assignment",
      "metadata": {
        "task_title": "Complete Python assignment",
        "priority": "high",
        "due_date": "2025-12-20T23:59:59Z",
        "estimated_minutes": 120
      },
      "created_at": "2025-12-16T10:30:00Z"
    },
    {
      "id": "123e4567-e89b-12d3-a456-426614174003",
      "user_id": "123e4567-e89b-12d3-a456-426614174001",
      "task_id": null,
      "event_type": "strategist_analysis",
      "description": "Strategist analyzed 5 tasks and generated 5 priority recommendations",
      "metadata": {
        "insight_count": 5,
        "tasks_analyzed": 5,
        "confidence_score": 0.95
      },
      "created_at": "2025-12-16T09:15:00Z"
    }
  ],
  "total": 42,
  "page": 1,
  "page_size": 50,
  "has_next": false
}
```

**Error Responses:**

`401 Unauthorized` - Missing or invalid JWT token
```json
{
  "detail": "Not authenticated. Please provide a valid access token."
}
```

`422 Unprocessable Entity` - Invalid query parameters
```json
{
  "detail": "Validation error in request data",
  "error_code": "VALIDATION_ERROR",
  "errors": [
    {
      "field": "limit",
      "message": "ensure this value is less than or equal to 100",
      "type": "value_error.number.not_le"
    }
  ]
}
```

---

## Data Models

### ActivityEntryResponse

```typescript
interface ActivityEntryResponse {
  id: string;                    // UUID
  user_id: string;               // UUID
  task_id: string | null;        // UUID or null
  event_type: EventType;         // Enum
  description: string;           // Human-readable description
  metadata: Record<string, any>; // Event-specific data
  created_at: string;            // ISO 8601 datetime
}
```

### ActivityListResponse

```typescript
interface ActivityListResponse {
  entries: ActivityEntryResponse[];
  total: number;      // Total matching entries
  page: number;       // Current page (1-indexed)
  page_size: number;  // Entries per page
  has_next: boolean;  // More pages available
}
```

---

## Event Metadata Schemas

### Task Events

**TASK_CREATED:**
```json
{
  "task_title": "string",
  "priority": "high" | "medium" | "low",
  "due_date": "ISO 8601 datetime or null",
  "estimated_minutes": number
}
```

**TASK_UPDATED:**
```json
{
  "task_title": "string",
  "changes": ["field1 updated", "field2 updated"],
  "priority": "high" | "medium" | "low"
}
```

**TASK_COMPLETED:**
```json
{
  "task_title": "string",
  "completed_at": "ISO 8601 datetime"
}
```

**TASK_DELETED:**
```json
{
  "task_title": "string"
}
```

### AI Events

**STRATEGIST_ANALYSIS:**
```json
{
  "insight_count": number,
  "tasks_analyzed": number,
  "confidence_score": number  // 0.0-1.0
}
```

**TIMEKEEPER_SCHEDULE:**
```json
{
  "blocks_scheduled": number,
  "tasks_scheduled": number,
  "total_study_hours": number
}
```

### System Notifications

**DEADLINE_REMINDER:**
```json
{
  "task_title": "string",
  "due_date": "ISO 8601 datetime",
  "hours_until_due": number
}
```

**OVERDUE_ALERT:**
```json
{
  "task_title": "string",
  "due_date": "ISO 8601 datetime",
  "days_overdue": number
}
```

---

## Usage Examples

### Get Last 7 Days of Activity

```bash
GET /api/v1/activity?days=7&limit=50
Authorization: Bearer <jwt_token>
```

### Filter by Task Events Only

```bash
GET /api/v1/activity?event_types=task_created&event_types=task_completed&event_types=task_updated
Authorization: Bearer <jwt_token>
```

### Filter by AI Events

```bash
GET /api/v1/activity?event_types=strategist_analysis&event_types=timekeeper_schedule
Authorization: Bearer <jwt_token>
```

### Pagination

```bash
# Page 1
GET /api/v1/activity?limit=20&offset=0
Authorization: Bearer <jwt_token>

# Page 2
GET /api/v1/activity?limit=20&offset=20
Authorization: Bearer <jwt_token>
```

### Get All-Time Activity

```bash
GET /api/v1/activity?days=0&limit=100
Authorization: Bearer <jwt_token>
```

---

## Implementation Notes

### Security
- All endpoints enforce row-level security - users can only access their own activity entries
- JWT token validation is required for all requests
- User ID is extracted from JWT token `sub` claim

### Performance
- Activity entries are indexed on `user_id`, `created_at`, and `event_type` for fast querying
- Composite index on `(user_id, created_at)` optimizes the default query pattern
- JSONB metadata column allows flexible event data without schema changes
- Maximum limit of 100 entries per request prevents excessive data transfer

### Ordering
- Entries are always ordered by `created_at DESC` (newest first)
- This provides a reverse-chronological activity feed

### Activity Logging
- Activity logging is fail-safe - errors in activity logging never break main operations
- All activity creation is wrapped in try/except blocks
- Missing activity entries are acceptable; they don't affect core functionality

### Future Enhancements
- Real-time activity updates via WebSocket
- Activity export (CSV/JSON)
- Activity search by description text
- Bulk delete old activity entries

---

## Testing

### Unit Tests
- `tests/unit/test_activity_stream.py` - Model and validation tests
- `tests/unit/test_activity_stream_repository.py` - Repository method tests

### Integration Tests
- `tests/integration/test_activity_stream_flow.py` - End-to-end activity logging tests

### Test Coverage
- ✅ All event types can be created
- ✅ Metadata structure validation
- ✅ Event type enum validation
- ✅ Repository filtering and pagination
- ✅ User isolation (row-level security)
- ✅ Task operation integration
- ✅ AI service integration

---

## Database Schema

```sql
CREATE TABLE activity_stream_entries (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id UUID REFERENCES tasks(id) ON DELETE SET NULL,
    event_type eventtype NOT NULL,
    description VARCHAR(1000) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX ix_activity_stream_entries_user_created
    ON activity_stream_entries(user_id, created_at);
CREATE INDEX ix_activity_stream_entries_user_event_type
    ON activity_stream_entries(user_id, event_type);
CREATE INDEX ix_activity_stream_entries_created_at
    ON activity_stream_entries(created_at);
CREATE INDEX ix_activity_stream_entries_event_type
    ON activity_stream_entries(event_type);
```

---

## Changelog

**Version 1.0.0 (2025-12-16)**
- Initial implementation of Activity Stream API
- Support for task events, AI events, and system notifications
- Filtering by event type and time range
- Pagination support
