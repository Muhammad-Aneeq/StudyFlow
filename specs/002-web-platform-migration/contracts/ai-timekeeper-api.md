# AI Timekeeper API Contract

**Version:** 1.0
**Agent:** The Timekeeper
**Feature:** User Story 4 - AI Timekeeper
**Date:** 2025-12-16

## Overview

The Timekeeper AI agent generates optimized study schedules using a backfill algorithm that:
- Prioritizes tasks by due date (earliest first)
- Fills earliest available time slots
- Balances workload across days (respects max_daily_hours limit)
- Adds 15-minute breaks between study sessions
- Validates no scheduling conflicts

**Algorithm:** Backfill with workload balancing
**Schedule TTL:** 24 hours
**Default Working Hours:** 9am - 9pm
**Default Max Daily Hours:** 8 hours

---

## Endpoints

### 1. GET /api/v1/ai/timekeeper/insights

**Summary:** Get latest Timekeeper schedule
**Description:** Retrieves the most recent non-expired study schedule from The Timekeeper AI agent.

**Authorization:** Required (JWT Bearer token)

**Request:**
```http
GET /api/v1/ai/timekeeper/insights HTTP/1.1
Host: api.studyflow.com
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "schedule_blocks": [
    {
      "task_id": "123e4567-e89b-12d3-a456-426614174001",
      "task_title": "Complete Physics Assignment",
      "start_time": "2025-12-17T09:00:00Z",
      "end_time": "2025-12-17T11:00:00Z",
      "duration_minutes": 120,
      "block_type": "study",
      "reasoning": "Scheduled early to tackle most urgent task when focus is highest"
    },
    {
      "task_id": null,
      "task_title": "Break",
      "start_time": "2025-12-17T11:00:00Z",
      "end_time": "2025-12-17T11:15:00Z",
      "duration_minutes": 15,
      "block_type": "break",
      "reasoning": "15-minute break for mental recovery"
    },
    {
      "task_id": "123e4567-e89b-12d3-a456-426614174002",
      "task_title": "Math Homework",
      "start_time": "2025-12-17T11:15:00Z",
      "end_time": "2025-12-17T12:15:00Z",
      "duration_minutes": 60,
      "block_type": "study",
      "reasoning": "Scheduled soon - due in 3 days"
    }
  ],
  "reasoning": "Generated a 5-day study schedule for 8 tasks. Your most urgent task 'Physics Assignment' is scheduled tomorrow morning. Tasks are distributed evenly to avoid cramming, with regular breaks included. You have 12 hours of focused study time planned.",
  "created_at": "2025-12-16T10:00:00Z",
  "expires_at": "2025-12-17T10:00:00Z",
  "total_study_hours": 12.0,
  "total_tasks_scheduled": 8
}
```

**Response (404 Not Found):**
```json
{
  "detail": "No valid Timekeeper schedule found. Generate a schedule to get study recommendations."
}
```

**Response (401 Unauthorized):**
```json
{
  "detail": "Not authenticated"
}
```

---

### 2. POST /api/v1/ai/timekeeper/schedule

**Summary:** Generate Timekeeper schedule
**Description:** Generates a fresh study schedule from The Timekeeper AI agent using backfill algorithm with customizable parameters.

**Authorization:** Required (JWT Bearer token)

**Request:**
```http
POST /api/v1/ai/timekeeper/schedule HTTP/1.1
Host: api.studyflow.com
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "start_date": "2025-12-17T00:00:00Z",
  "end_date": "2025-12-24T23:59:59Z",
  "working_hours_start": 9,
  "working_hours_end": 21,
  "max_daily_hours": 8,
  "force_refresh": false
}
```

**Request Body Schema:**
```typescript
{
  start_date?: string;           // ISO 8601 datetime (UTC), defaults to now
  end_date?: string;             // ISO 8601 datetime (UTC), defaults to now + 7 days
  working_hours_start?: number;  // 0-23, defaults to 9 (9am)
  working_hours_end?: number;    // 1-24, defaults to 21 (9pm)
  max_daily_hours?: number;      // 1-16, defaults to 8
  force_refresh?: boolean;       // Force new schedule even if cached, defaults to false
}
```

**All fields are optional.** Omitting the request body uses all defaults.

**Response (200 OK):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "schedule_blocks": [
    {
      "task_id": "123e4567-e89b-12d3-a456-426614174001",
      "task_title": "Complete Physics Assignment",
      "start_time": "2025-12-17T09:00:00Z",
      "end_time": "2025-12-17T11:00:00Z",
      "duration_minutes": 120,
      "block_type": "study",
      "reasoning": "Scheduled early to tackle most urgent task when focus is highest"
    }
  ],
  "reasoning": "Generated a 5-day study schedule for 8 tasks...",
  "created_at": "2025-12-16T10:00:00Z",
  "expires_at": "2025-12-17T10:00:00Z",
  "total_study_hours": 12.0,
  "total_tasks_scheduled": 8
}
```

**Response (401 Unauthorized):**
```json
{
  "detail": "Not authenticated"
}
```

**Response (422 Validation Error):**
```json
{
  "detail": [
    {
      "loc": ["body", "working_hours_end"],
      "msg": "working_hours_end must be greater than working_hours_start",
      "type": "value_error"
    }
  ]
}
```

---

## Data Models

### ScheduleBlock

Represents a single time block in the schedule (study session or break).

```typescript
interface ScheduleBlock {
  task_id: string | null;        // Task UUID (null for breaks)
  task_title: string;             // Task title or "Break"
  start_time: string;             // ISO 8601 datetime (UTC)
  end_time: string;               // ISO 8601 datetime (UTC)
  duration_minutes: number;       // Block duration (>= 1)
  block_type: "study" | "break";  // Block type
  reasoning: string;              // Explanation for scheduling
}
```

**Constraints:**
- `end_time` must be after `start_time`
- `block_type` must be either "study" or "break"
- `duration_minutes` must be positive integer
- Break blocks have `task_id = null`
- Study blocks have `task_id != null`

### TimekeeperInsightResponse

Complete schedule response with metadata.

```typescript
interface TimekeeperInsightResponse {
  id: string;                     // Insight UUID
  schedule_blocks: ScheduleBlock[]; // Ordered schedule blocks
  reasoning: string;              // Human-readable explanation
  created_at: string;             // ISO 8601 datetime (UTC)
  expires_at: string;             // ISO 8601 datetime (UTC, created_at + 24 hours)
  total_study_hours: number;      // Total study time in hours (excludes breaks)
  total_tasks_scheduled: number;  // Count of unique tasks scheduled
}
```

---

## Algorithm Details

### Backfill Algorithm

The Timekeeper uses a backfill algorithm to generate schedules:

1. **Sort Tasks:** Order incomplete tasks by due date (earliest first)
2. **Initialize:** Start at current time or `start_date`
3. **For Each Task:**
   - Find next available time slot within working hours
   - Check if block fits before `end_date`
   - Check if adding block would exceed `max_daily_hours` for the day
   - If day is full, move to next working day
   - Create study block
   - Add 15-minute break (if not last task of the day)
4. **Validate:** Ensure no overlapping blocks
5. **Generate Reasoning:** Create human-readable explanation

### Workload Balancing

- **Max Daily Hours:** No day exceeds `max_daily_hours` of study time
- **Breaks Don't Count:** Breaks are not included in daily hour limits
- **Redistribution:** If a day would exceed limit, later tasks move to next day

### Break Management

- **Duration:** All breaks are exactly 15 minutes
- **Placement:** Breaks added between consecutive study blocks on same day
- **No End-of-Day Break:** Last study block of the day has no following break
- **Block Type:** Breaks have `block_type = "break"` and `task_id = null`

### Conflict Detection

- **No Overlaps:** Each block's `end_time` ≤ next block's `start_time`
- **Validation:** Algorithm validates no overlaps before returning schedule
- **Error Handling:** If overlap detected, raises `ValueError`

---

## Business Rules

### Schedule Generation

1. **Only Incomplete Tasks:** Only schedules tasks with `completed = false`
2. **Tasks With Time Estimates:** Skips tasks without `estimated_minutes`
3. **Due Date Priority:** Tasks with earlier due dates scheduled first
4. **No Due Date:** Tasks without due dates scheduled last
5. **Working Hours Constraint:** Only schedules within `working_hours_start` to `working_hours_end`
6. **End Date Boundary:** Tasks must fit before `end_date` (partial scheduling if insufficient time)

### Schedule Caching

1. **24-Hour TTL:** Schedules expire 24 hours after creation
2. **Cache Return:** If `force_refresh=false` and valid cached schedule exists, returns cached version
3. **Expiry Check:** Expired schedules are not returned (404 returned instead)
4. **Automatic Regeneration:** Frontend should regenerate schedule when:
   - New task created
   - Task priority/due date changed
   - Task completed
   - Task deleted
   - Schedule expired

---

## Error Handling

### Common Errors

**401 Unauthorized:**
- Missing or invalid JWT token
- Token expired
- User not found

**404 Not Found:**
- No valid schedule exists (all expired or never generated)
- Call `POST /timekeeper/schedule` to generate

**422 Validation Error:**
- Invalid request parameters (e.g., `end_date` before `start_date`)
- Invalid `block_type` value
- Invalid hour ranges

**500 Internal Server Error:**
- Database connection failure
- Scheduling algorithm error

---

## Rate Limiting

**Per User:**
- GET `/insights`: 60 requests/minute
- POST `/schedule`: 10 requests/minute

**Reasoning:** Schedule generation is computationally expensive, so POST is rate-limited more strictly.

---

## Usage Examples

### Example 1: Generate Default Schedule

**Request:**
```bash
curl -X POST https://api.studyflow.com/api/v1/ai/timekeeper/schedule \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json"
```

Uses defaults:
- Start: now
- End: now + 7 days
- Working hours: 9am-9pm
- Max daily hours: 8

### Example 2: Custom Weekend Schedule

**Request:**
```bash
curl -X POST https://api.studyflow.com/api/v1/ai/timekeeper/schedule \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "start_date": "2025-12-21T00:00:00Z",
    "end_date": "2025-12-22T23:59:59Z",
    "working_hours_start": 10,
    "working_hours_end": 18,
    "max_daily_hours": 6
  }'
```

Generates weekend schedule:
- Saturday-Sunday only
- 10am-6pm working hours
- Max 6 hours/day

### Example 3: Force Refresh After Task Change

**Request:**
```bash
curl -X POST https://api.studyflow.com/api/v1/ai/timekeeper/schedule \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"force_refresh": true}'
```

Forces new schedule generation even if cached schedule exists.

---

## Frontend Integration Guide

### Recommended Flow

1. **On Page Load:**
   - Try `GET /timekeeper/insights` first
   - If 404, call `POST /timekeeper/schedule` to generate

2. **After Task Changes:**
   - Call `POST /timekeeper/schedule` with `force_refresh: true`
   - Show loading indicator during generation
   - Update UI with new schedule

3. **Schedule Display:**
   - Group blocks by day
   - Show study blocks with task titles
   - Show breaks visually distinct (gray color)
   - Highlight current/next block
   - Show total hours per day

4. **Expiry Handling:**
   - Check `expires_at` field
   - Show "Schedule expires in X hours" warning
   - Auto-regenerate when expired

---

## Testing Checklist

### Unit Tests (T186-T188)
- ✅ Backfill algorithm orders tasks by due date
- ✅ Workload balancing respects max_daily_hours
- ✅ Conflict detection prevents overlaps
- ✅ Break management adds 15-min breaks
- ✅ Working hours constraint enforced

### Integration Tests (T161, T163-T164)
- ✅ Complete schedule generation flow
- ✅ Schedule persisted and cached
- ✅ Schedule expiration after 24 hours
- ✅ Auto-adjustment on task changes

---

## Version History

**v1.0 (2025-12-16):**
- Initial API design
- Backfill algorithm implementation
- Workload balancing
- Break management
- Conflict detection
- 24-hour TTL

**Future Enhancements:**
- Calendar integration (Google Calendar, Outlook)
- Recurring tasks support
- Multi-day task splitting
- Study session preferences (morning/afternoon/evening)
- Break duration customization
- Task difficulty-based time estimation
