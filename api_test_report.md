# Backend API Test Report

## Test Results (2025-12-17 - Updated 10:50 UTC)

### ✅ Fixed Issues

#### 1. Type Annotation Mismatch in Backend Routers
**Problem:** All router endpoints had `current_user: dict` type annotation, but `get_current_user()` dependency returns a `User` object. This caused FastAPI to improperly handle the User object, leading to `TypeError: 'User' object is not subscriptable` on all protected endpoints.

**Fix Applied:**
- Added `from app.models.user import User` import to all 4 router files:
  - `backend/app/routers/tasks.py`
  - `backend/app/routers/courses.py`
  - `backend/app/routers/activity.py`
  - `backend/app/routers/ai_agents.py`
- Changed all function signatures from `current_user: dict = Depends(get_current_user)` to `current_user: User = Depends(get_current_user)`

**Result:** Tasks and Courses endpoints now work correctly

---

#### 2. Frontend Response Schema Mismatch

**Problem:** Frontend TypeScript types didn't match backend API response schemas, causing `Cannot read properties of undefined (reading 'length')` errors on tasks and courses pages.

**Mismatches Found:**
- **Tasks API:**
  - Backend returns: `{ items: Task[], total: number, page: number, page_size: number, has_next: boolean }`
  - Frontend expected: `{ data: Task[], pagination: {...}, meta: {...} }`
- **Courses API:**
  - Backend returns: `Course[]` (array directly)
  - Frontend expected: `{ data: Course[], pagination: {...} }`

**Fix Applied:**
1. Updated `frontend/types/task.ts`:
   - Changed `TaskListResponse.data` to `TaskListResponse.items`
   - Removed `pagination` and `meta` properties
   - Added `total`, `page`, `page_size`, `has_next` to match backend
2. Updated `frontend/types/course.ts`:
   - Changed `CourseListResponse` from interface to type alias: `Course[]`
   - Removed wrapper object structure
3. Updated `frontend/app/(dashboard)/dashboard/tasks/page.tsx`:
   - Changed `setTasks(tasksResponse.data)` to `setTasks(tasksResponse.items)`
   - Changed `setCourses(coursesResponse.data)` to `setCourses(coursesResponse)`
4. Updated `frontend/app/(dashboard)/dashboard/courses/page.tsx`:
   - Changed `setCourses(response.data)` to `setCourses(response)`

**Result:** Frontend now correctly parses backend responses, no more `.length` undefined errors

---

### ✅ Working Endpoints

| Endpoint | Method | Status | Notes |
|----------|--------|--------|-------|
| `/api/v1/auth/register` | POST | ✅ PASS | Successfully creates user and sets cookies |
| `/api/v1/users/me` | GET | ✅ PASS | Returns current user with valid cookies |
| `/api/v1/tasks/` | GET | ✅ PASS | Returns paginated task list (empty for new user) |
| `/api/v1/courses/` | GET | ✅ PASS | Returns course list (empty for new user) |

---

### ❌ Issues Requiring Database Schema Fixes

#### 1. Activity Stream Endpoint - Column Name Mismatch

**Error:**
```
asyncpg.exceptions.UndefinedColumnError: column activity_stream_entries.event_metadata does not exist
```

**Location:** `backend/app/routers/activity.py:92` → `backend/app/repositories/activity_stream_repository.py:150`

**Root Cause:** SQLModel is trying to access a column named `event_metadata`, but the actual database column is named `metadata`

**Fix Required:**
- Check `backend/app/models/activity_stream_entry.py` model definition
- Ensure the SQLModel field name matches the database schema
- Either rename the model field to `metadata` OR update the database column to `event_metadata`

---

#### 2. AI Agent Endpoints - Timezone Aware/Naive DateTime Mismatch

**Error:**
```
TypeError: can't subtract offset-naive and offset-aware datetimes
asyncpg.exceptions.DataError: invalid input for query argument $2: datetime.datetime(2025, 12, 17, 5, 34, 1... (can't subtract offset-naive and offset-aware datetimes)
```

**Affected Endpoints:**
- `/api/v1/ai/strategist/insights`
- `/api/v1/ai/timekeeper/insights`

**Locations:**
- `backend/app/services/strategist.py:573` (get_latest_valid_insight)
- `backend/app/services/timekeeper.py:663` (get_latest_valid_insight)

**Root Cause:** Database schema uses `TIMESTAMP WITHOUT TIME ZONE`, but the code is passing timezone-aware datetime objects with `tzinfo=datetime.timezone.utc`. PostgreSQL/asyncpg cannot compare timezone-naive and timezone-aware datetimes.

**SQL Context:**
```sql
WHERE ai_insights_strategist.expires_at > $2::TIMESTAMP WITHOUT TIME ZONE
-- Parameter: datetime.datetime(2025, 12, 17, 5, 34, 1, 11952, tzinfo=datetime.timezone.utc)
```

**Fix Options:**
1. **Option A (Recommended):** Remove timezone info from datetime objects before querying:
   ```python
   now = datetime.now(timezone.utc).replace(tzinfo=None)
   ```
2. **Option B:** Change database schema to use `TIMESTAMP WITH TIME ZONE` (requires migration)

---

### 📋 Endpoints Not Yet Tested

| Endpoint | Method | Status |
|----------|--------|--------|
| `/api/v1/auth/login` | POST | ⏳ NOT TESTED |
| `/api/v1/auth/logout` | POST | ⏳ NOT TESTED |
| `/api/v1/auth/refresh` | POST | ⏳ NOT TESTED |
| `/api/v1/tasks` (create) | POST | ⏳ NOT TESTED |
| `/api/v1/tasks/{id}` (get) | GET | ⏳ NOT TESTED |
| `/api/v1/tasks/{id}` (update) | PATCH | ⏳ NOT TESTED |
| `/api/v1/tasks/{id}` (delete) | DELETE | ⏳ NOT TESTED |
| `/api/v1/ai/strategist/analyze` | POST | ⏳ NOT TESTED |
| `/api/v1/ai/timekeeper/schedule` | POST | ⏳ NOT TESTED |

---

## Next Steps

1. **Priority 1 - Fix Activity Stream Column:**
   - Investigate ActivityStreamEntry model
   - Align model field name with database schema

2. **Priority 2 - Fix AI Agent Timezone Issue:**
   - Update strategist.py and timekeeper.py to use timezone-naive datetimes when querying
   - Test both AI endpoints

3. **Priority 3 - Complete Endpoint Testing:**
   - Test remaining CRUD operations
   - Test login/logout flows
   - Test AI agent POST endpoints
