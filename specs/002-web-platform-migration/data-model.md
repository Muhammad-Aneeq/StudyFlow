# Data Model: Web Platform Migration

**Feature**: 002-web-platform-migration
**Created**: 2025-12-16
**Status**: Draft
**ORM**: SQLModel (SQLAlchemy + Pydantic)
**Database**: Neon Serverless PostgreSQL

---

## Entity Relationship Diagram

```mermaid
erDiagram
    User ||--o{ Task : owns
    User ||--o{ Course : owns
    User ||--o{ ActivityStreamEntry : has
    User ||--o{ AIInsightStrategist : receives
    User ||--o{ AIInsightTimekeeper : receives
    Course ||--o{ Task : categorizes
    Task ||--o{ ActivityStreamEntry : triggers
    Task ||--o{ AIInsightStrategist : analyzed_by
    Task ||--o{ AIInsightTimekeeper : scheduled_by

    User {
        uuid id PK
        varchar email UK
        varchar hashed_password
        boolean is_active
        boolean is_verified
        timestamp created_at
        timestamp updated_at
    }

    Task {
        uuid id PK
        uuid user_id FK
        uuid course_id FK
        varchar title
        text description
        timestamp due_date
        varchar priority
        integer estimated_minutes
        integer importance
        boolean completed
        timestamp completed_at
        timestamp created_at
        timestamp updated_at
    }

    Course {
        uuid id PK
        uuid user_id FK
        varchar name
        varchar color_hex
        timestamp created_at
        timestamp updated_at
    }

    ActivityStreamEntry {
        uuid id PK
        uuid user_id FK
        uuid task_id FK
        varchar event_type
        text description
        jsonb metadata
        timestamp created_at
    }

    AIInsightStrategist {
        uuid id PK
        uuid user_id FK
        varchar recommended_priority
        text reasoning
        jsonb affected_task_ids
        timestamp created_at
        timestamp expires_at
    }

    AIInsightTimekeeper {
        uuid id PK
        uuid user_id FK
        jsonb schedule_blocks
        text reasoning
        jsonb affected_task_ids
        timestamp created_at
        timestamp expires_at
    }
```

---

## Entity Definitions

### User

Represents an individual student account with authentication credentials and workspace isolation.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Primary key using UUID v4 for distributed system compatibility |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Student's email address for authentication (lowercase normalized) |
| hashed_password | VARCHAR(255) | NOT NULL | Bcrypt hashed password (never store plaintext) |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | Account active status (soft disable without deletion) |
| is_verified | BOOLEAN | NOT NULL, DEFAULT FALSE | Email verification status (future phase: email verification) |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Account creation timestamp (UTC) |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last modification timestamp (UTC, auto-updated) |

**Relationships**:
- Has many `Task` (one-to-many via `Task.user_id`)
- Has many `Course` (one-to-many via `Course.user_id`)
- Has many `ActivityStreamEntry` (one-to-many via `ActivityStreamEntry.user_id`)
- Receives many `AIInsightStrategist` (one-to-many via `AIInsightStrategist.user_id`)
- Receives many `AIInsightTimekeeper` (one-to-many via `AIInsightTimekeeper.user_id`)

**Indexes**:
- `users_email_idx` - UNIQUE B-tree index on `email` (authentication lookups, enforces uniqueness)
- `users_is_active_idx` - B-tree index on `is_active` (filter active accounts)
- `users_created_at_idx` - B-tree index on `created_at` (analytics, user growth queries)

**Validation Rules**:
- Email format: RFC 5322 compliant regex `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`
- Email normalization: Convert to lowercase before storage
- Password strength (enforced before hashing):
  - Minimum 8 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one digit
  - At least one special character from `!@#$%^&*()_+-=[]{}|;:,.<>?`
- Password hashing: Bcrypt with cost factor 12
- Email uniqueness: Case-insensitive (enforced via lowercase normalization)

**Security Considerations**:
- Never return `hashed_password` in API responses
- Rate limit authentication attempts (5 failed attempts = 15 minute lockout)
- Session management uses secure HTTP-only cookies
- GDPR compliance: Implement hard delete endpoint for account deletion requests

---

### Task

Represents an academic task or assignment owned by a specific user with scheduling and priority metadata.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Primary key using UUID v4 |
| user_id | UUID | FK(User.id), NOT NULL, ON DELETE CASCADE | Owner of the task (data isolation key) |
| course_id | UUID | FK(Course.id), NULL, ON DELETE SET NULL | Associated course/subject (optional) |
| title | VARCHAR(255) | NOT NULL | Task name/title (e.g., "Complete Math Problem Set 5") |
| description | TEXT | NULL | Detailed task description or notes |
| due_date | TIMESTAMP | NULL | Task deadline (UTC timezone) |
| priority | VARCHAR(20) | NOT NULL, DEFAULT 'medium' | Priority level: 'high', 'medium', 'low' |
| estimated_minutes | INTEGER | NULL, CHECK (estimated_minutes > 0) | Estimated time to complete in minutes |
| importance | INTEGER | NULL, CHECK (importance BETWEEN 1 AND 5) | User-defined importance (1=low, 5=critical) |
| completed | BOOLEAN | NOT NULL, DEFAULT FALSE | Completion status |
| completed_at | TIMESTAMP | NULL | Completion timestamp (UTC, set when completed=TRUE) |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Creation timestamp (UTC) |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last modification timestamp (UTC, auto-updated) |

**Relationships**:
- Belongs to one `User` (many-to-one via `user_id`)
- Belongs to one `Course` (many-to-one via `course_id`, optional)
- Triggers many `ActivityStreamEntry` (one-to-many when task events occur)
- Analyzed by many `AIInsightStrategist` (many-to-many via JSONB array `affected_task_ids`)
- Scheduled by many `AIInsightTimekeeper` (many-to-many via JSONB array `affected_task_ids`)

**Indexes**:
- `tasks_user_id_idx` - B-tree index on `user_id` (primary data isolation filter, critical)
- `tasks_course_id_idx` - B-tree index on `course_id` (filter tasks by course)
- `tasks_due_date_idx` - B-tree index on `due_date` (deadline queries, urgency calculations)
- `tasks_priority_idx` - B-tree index on `priority` (priority-based sorting)
- `tasks_completed_idx` - B-tree index on `completed` (filter active vs completed tasks)
- `tasks_user_due_date_idx` - Composite B-tree index on `(user_id, due_date)` (user's upcoming tasks)
- `tasks_user_priority_idx` - Composite B-tree index on `(user_id, priority, due_date)` (prioritized task list)

**Validation Rules**:
- Title: 1-255 characters, non-empty after trimming whitespace
- Priority: Enum validation ['high', 'medium', 'low'] (case-insensitive, stored lowercase)
- Estimated minutes: Positive integer if provided (1-10080 max = 1 week)
- Importance: Integer between 1 and 5 inclusive
- Due date: Can be in the past (overdue tasks valid), no future limit
- Completed logic: When `completed` changes from FALSE to TRUE, set `completed_at` to NOW()
- Completed logic: When `completed` changes from TRUE to FALSE, set `completed_at` to NULL

**Business Rules**:
- Overdue tasks: `due_date < NOW() AND completed = FALSE`
- Urgent tasks: `due_date BETWEEN NOW() AND NOW() + INTERVAL '24 hours' AND completed = FALSE`
- When task is deleted, cascade delete related `ActivityStreamEntry` records
- When course is deleted, task's `course_id` set to NULL (orphaned tasks allowed)

---

### Course

Represents an academic course or subject area for task categorization and organization.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Primary key using UUID v4 |
| user_id | UUID | FK(User.id), NOT NULL, ON DELETE CASCADE | Owner of the course (data isolation key) |
| name | VARCHAR(100) | NOT NULL | Course name (e.g., "Calculus I", "World History") |
| color_hex | VARCHAR(7) | NULL, CHECK (color_hex ~ '^#[0-9A-Fa-f]{6}$') | Hex color code for visual organization (e.g., "#FF5733") |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Creation timestamp (UTC) |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last modification timestamp (UTC, auto-updated) |

**Relationships**:
- Belongs to one `User` (many-to-one via `user_id`)
- Categorizes many `Task` (one-to-many via `Task.course_id`)

**Indexes**:
- `courses_user_id_idx` - B-tree index on `user_id` (data isolation filter)
- `courses_user_name_idx` - Composite UNIQUE B-tree index on `(user_id, name)` (prevent duplicate course names per user)

**Validation Rules**:
- Name: 1-100 characters, non-empty after trimming whitespace
- Name uniqueness: Case-insensitive uniqueness per user (normalize to lowercase for comparison)
- Color hex format: Optional, must match regex `^#[0-9A-Fa-f]{6}$` if provided
- Default color palette: Suggest preset colors if not provided (see business logic)

**Business Rules**:
- Course names are case-insensitive unique per user
- When course is deleted, associated tasks have `course_id` set to NULL (orphaned, not deleted)
- Default color palette (assigned round-robin if user doesn't specify):
  - `#3B82F6` (Blue)
  - `#10B981` (Green)
  - `#F59E0B` (Amber)
  - `#EF4444` (Red)
  - `#8B5CF6` (Purple)
  - `#EC4899` (Pink)

---

### ActivityStreamEntry

Represents logged events displayed in the user's activity stream for transparency and audit trail.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Primary key using UUID v4 |
| user_id | UUID | FK(User.id), NOT NULL, ON DELETE CASCADE | Owner of the activity entry (data isolation key) |
| task_id | UUID | FK(Task.id), NULL, ON DELETE CASCADE | Related task (optional, null for non-task events) |
| event_type | VARCHAR(50) | NOT NULL | Event category (see event type enum below) |
| description | TEXT | NOT NULL | Human-readable event description |
| metadata | JSONB | NULL | Flexible event-specific data (e.g., changed fields, AI reasoning) |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Event timestamp (UTC) |

**Relationships**:
- Belongs to one `User` (many-to-one via `user_id`)
- Optionally references one `Task` (many-to-one via `task_id`)

**Indexes**:
- `activity_user_id_idx` - B-tree index on `user_id` (data isolation filter)
- `activity_created_at_idx` - B-tree index on `created_at DESC` (chronological sorting)
- `activity_user_created_idx` - Composite B-tree index on `(user_id, created_at DESC)` (user's activity stream)
- `activity_event_type_idx` - B-tree index on `event_type` (filter by event category)
- `activity_metadata_idx` - GIN index on `metadata` (JSONB queries for metadata filtering)

**Event Types** (enforced via application-level enum):
- `task_created` - New task added
- `task_updated` - Task modified
- `task_completed` - Task marked complete
- `task_deleted` - Task removed
- `strategist_analysis` - The Strategist updated priorities
- `timekeeper_schedule` - The Timekeeper suggested schedule
- `deadline_reminder` - Task deadline approaching (within 24 hours)
- `overdue_alert` - Task is overdue
- `course_created` - New course added
- `course_updated` - Course modified
- `course_deleted` - Course removed

**Metadata JSONB Structure** (examples by event type):

```json
// task_updated
{
  "changed_fields": ["priority", "due_date"],
  "old_values": {"priority": "low", "due_date": "2025-12-20T10:00:00Z"},
  "new_values": {"priority": "high", "due_date": "2025-12-18T10:00:00Z"}
}

// strategist_analysis
{
  "analysis_type": "priority_recalculation",
  "affected_tasks": ["uuid1", "uuid2"],
  "reasoning": "Approaching deadline for Math Assignment prioritized to high"
}

// timekeeper_schedule
{
  "schedule_type": "daily_plan",
  "suggested_blocks": [
    {"task_id": "uuid1", "start": "14:00", "end": "15:30"},
    {"task_id": "uuid2", "start": "16:00", "end": "17:00"}
  ]
}
```

**Validation Rules**:
- Event type: Must match one of the predefined event types (application-level validation)
- Description: 1-2000 characters, non-empty
- Metadata: Valid JSON structure, max size 10KB

**Business Rules**:
- Activity stream displays last 7 days by default (older entries archived, not deleted)
- Activity entries are append-only (never updated, only created)
- When task is deleted, related activity entries are cascade deleted
- Activity retention: Archive entries older than 90 days to separate table (future optimization)

---

### AIInsightStrategist

Represents priority recommendations generated by The Strategist AI agent.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Primary key using UUID v4 |
| user_id | UUID | FK(User.id), NOT NULL, ON DELETE CASCADE | User receiving the insight (data isolation key) |
| recommended_priority | VARCHAR(20) | NOT NULL | Recommended priority level: 'high', 'medium', 'low' |
| reasoning | TEXT | NOT NULL | Explanation of why this priority was recommended |
| affected_task_ids | JSONB | NOT NULL | Array of task UUIDs analyzed in this insight |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Insight generation timestamp (UTC) |
| expires_at | TIMESTAMP | NOT NULL | Expiration timestamp (insights stale after 24 hours) |

**Relationships**:
- Belongs to one `User` (many-to-one via `user_id`)
- References many `Task` (many-to-many via JSONB array `affected_task_ids`)

**Indexes**:
- `strategist_user_id_idx` - B-tree index on `user_id` (data isolation filter)
- `strategist_created_at_idx` - B-tree index on `created_at DESC` (latest insights)
- `strategist_expires_at_idx` - B-tree index on `expires_at` (cleanup expired insights)
- `strategist_affected_tasks_idx` - GIN index on `affected_task_ids` (JSONB array queries)

**Validation Rules**:
- Recommended priority: Enum validation ['high', 'medium', 'low']
- Reasoning: 10-2000 characters, must explain the recommendation
- Affected task IDs: JSONB array of valid UUID strings, minimum 1 task
- Expiration: `expires_at` must be after `created_at` (typically `created_at + 24 hours`)

**Business Rules**:
- Insights expire after 24 hours and should be regenerated
- Cleanup job runs daily to delete insights where `expires_at < NOW() - INTERVAL '7 days'`
- When insight is generated, create corresponding `ActivityStreamEntry` of type `strategist_analysis`
- Only display most recent non-expired insight per user

**JSONB Structure for affected_task_ids**:

```json
["550e8400-e29b-41d4-a716-446655440001", "550e8400-e29b-41d4-a716-446655440002"]
```

---

### AIInsightTimekeeper

Represents schedule optimization suggestions generated by The Timekeeper AI agent.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, NOT NULL | Primary key using UUID v4 |
| user_id | UUID | FK(User.id), NOT NULL, ON DELETE CASCADE | User receiving the insight (data isolation key) |
| schedule_blocks | JSONB | NOT NULL | Array of suggested time blocks for tasks |
| reasoning | TEXT | NOT NULL | Explanation of schedule optimization strategy |
| affected_task_ids | JSONB | NOT NULL | Array of task UUIDs included in schedule |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Insight generation timestamp (UTC) |
| expires_at | TIMESTAMP | NOT NULL | Expiration timestamp (schedules stale after 24 hours) |

**Relationships**:
- Belongs to one `User` (many-to-one via `user_id`)
- References many `Task` (many-to-many via JSONB array `affected_task_ids`)

**Indexes**:
- `timekeeper_user_id_idx` - B-tree index on `user_id` (data isolation filter)
- `timekeeper_created_at_idx` - B-tree index on `created_at DESC` (latest insights)
- `timekeeper_expires_at_idx` - B-tree index on `expires_at` (cleanup expired insights)
- `timekeeper_schedule_blocks_idx` - GIN index on `schedule_blocks` (JSONB queries)
- `timekeeper_affected_tasks_idx` - GIN index on `affected_task_ids` (JSONB array queries)

**Validation Rules**:
- Schedule blocks: JSONB array of time block objects (see structure below)
- Reasoning: 10-2000 characters, must explain scheduling logic
- Affected task IDs: JSONB array of valid UUID strings, minimum 1 task
- Expiration: `expires_at` must be after `created_at` (typically `created_at + 24 hours`)

**Business Rules**:
- Schedules expire after 24 hours and should be regenerated
- Cleanup job runs daily to delete insights where `expires_at < NOW() - INTERVAL '7 days'`
- When insight is generated, create corresponding `ActivityStreamEntry` of type `timekeeper_schedule`
- Only display most recent non-expired schedule per user
- Time blocks must not overlap within a single schedule

**JSONB Structure for schedule_blocks**:

```json
[
  {
    "task_id": "550e8400-e29b-41d4-a716-446655440001",
    "task_title": "Complete Math Problem Set",
    "suggested_start": "2025-12-17T14:00:00Z",
    "suggested_end": "2025-12-17T15:30:00Z",
    "duration_minutes": 90,
    "priority_rank": 1
  },
  {
    "task_id": "550e8400-e29b-41d4-a716-446655440002",
    "task_title": "Read History Chapter 5",
    "suggested_start": "2025-12-17T16:00:00Z",
    "suggested_end": "2025-12-17T17:00:00Z",
    "duration_minutes": 60,
    "priority_rank": 2
  }
]
```

---

## Data Isolation Strategy

### Multi-Tenant Architecture

StudyFlow implements **Row-Level Security** through application-enforced data isolation. All queries MUST filter by `user_id` to ensure users can only access their own data.

**Core Principle**: Every table with user-specific data includes a `user_id` foreign key to the `User` table. All queries filtering, inserting, updating, or deleting records MUST include a `WHERE user_id = <authenticated_user_id>` clause.

### Isolation Enforcement Layers

#### 1. Database Layer (Foreign Key Constraints)

```sql
-- All user-owned tables have foreign key constraints
ALTER TABLE tasks
  ADD CONSTRAINT fk_tasks_user
  FOREIGN KEY (user_id) REFERENCES users(id)
  ON DELETE CASCADE;

ALTER TABLE courses
  ADD CONSTRAINT fk_courses_user
  FOREIGN KEY (user_id) REFERENCES users(id)
  ON DELETE CASCADE;

ALTER TABLE activity_stream_entries
  ADD CONSTRAINT fk_activity_user
  FOREIGN KEY (user_id) REFERENCES users(id)
  ON DELETE CASCADE;
```

**CASCADE DELETE**: When a user account is deleted, all owned records (tasks, courses, activities, AI insights) are automatically deleted.

#### 2. ORM Layer (SQLModel Query Filters)

All SQLModel queries MUST include user_id filtering:

```python
# CORRECT: Always filter by authenticated user_id
def get_user_tasks(db: Session, user_id: UUID) -> List[Task]:
    return db.query(Task).filter(Task.user_id == user_id).all()

def get_task_by_id(db: Session, task_id: UUID, user_id: UUID) -> Optional[Task]:
    return db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == user_id  # Critical: prevents cross-user access
    ).first()

# INCORRECT: Missing user_id filter (security vulnerability)
def get_task_by_id_UNSAFE(db: Session, task_id: UUID) -> Optional[Task]:
    return db.query(Task).filter(Task.id == task_id).first()  # DANGER: No isolation
```

#### 3. API Layer (Authorization Checks)

Every API endpoint MUST:
1. Authenticate the request (extract user from session/token)
2. Validate the user has permission to access the resource
3. Pass `user_id` to database queries for filtering

```python
# FastAPI endpoint example
@router.get("/tasks/{task_id}")
async def get_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),  # Authentication
    db: Session = Depends(get_db)
):
    task = get_task_by_id(db, task_id, current_user.id)  # Authorization via user_id
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
```

### Data Isolation Checklist

For every database operation, verify:

- [ ] Query includes `WHERE user_id = <authenticated_user_id>`
- [ ] User cannot access resources by guessing UUIDs
- [ ] User cannot modify other users' data via API manipulation
- [ ] Foreign key constraints enforce referential integrity
- [ ] ON DELETE CASCADE prevents orphaned records
- [ ] API endpoints validate ownership before returning data
- [ ] Error messages don't leak existence of other users' data (404 for both "not found" and "not authorized")

### Index Strategy for Data Isolation

All user-scoped queries benefit from composite indexes starting with `user_id`:

```sql
-- Optimizes: SELECT * FROM tasks WHERE user_id = ? AND due_date < NOW()
CREATE INDEX tasks_user_due_date_idx ON tasks(user_id, due_date);

-- Optimizes: SELECT * FROM tasks WHERE user_id = ? ORDER BY priority, due_date
CREATE INDEX tasks_user_priority_idx ON tasks(user_id, priority, due_date);

-- Optimizes: SELECT * FROM activity_stream_entries WHERE user_id = ? ORDER BY created_at DESC
CREATE INDEX activity_user_created_idx ON activity_stream_entries(user_id, created_at DESC);
```

**Index Order**: Always place `user_id` first in composite indexes for user-scoped queries to enable index-only scans.

---

## Performance Optimization Strategy

### Indexing Summary

| Table | Index Name | Columns | Type | Purpose |
|-------|-----------|---------|------|---------|
| users | users_pkey | id | B-tree PK | Primary key lookup |
| users | users_email_idx | email | B-tree UNIQUE | Authentication, uniqueness |
| users | users_is_active_idx | is_active | B-tree | Filter active accounts |
| users | users_created_at_idx | created_at | B-tree | Analytics queries |
| tasks | tasks_pkey | id | B-tree PK | Primary key lookup |
| tasks | tasks_user_id_idx | user_id | B-tree FK | Data isolation filter |
| tasks | tasks_course_id_idx | course_id | B-tree FK | Filter by course |
| tasks | tasks_due_date_idx | due_date | B-tree | Deadline queries |
| tasks | tasks_priority_idx | priority | B-tree | Priority filtering |
| tasks | tasks_completed_idx | completed | B-tree | Filter active/completed |
| tasks | tasks_user_due_date_idx | user_id, due_date | B-tree Composite | Upcoming tasks per user |
| tasks | tasks_user_priority_idx | user_id, priority, due_date | B-tree Composite | Prioritized task list |
| courses | courses_pkey | id | B-tree PK | Primary key lookup |
| courses | courses_user_id_idx | user_id | B-tree FK | Data isolation filter |
| courses | courses_user_name_idx | user_id, name | B-tree UNIQUE Composite | Unique course names per user |
| activity_stream_entries | activity_pkey | id | B-tree PK | Primary key lookup |
| activity_stream_entries | activity_user_id_idx | user_id | B-tree FK | Data isolation filter |
| activity_stream_entries | activity_created_at_idx | created_at DESC | B-tree | Chronological sorting |
| activity_stream_entries | activity_user_created_idx | user_id, created_at DESC | B-tree Composite | User's activity stream |
| activity_stream_entries | activity_event_type_idx | event_type | B-tree | Filter by event type |
| activity_stream_entries | activity_metadata_idx | metadata | GIN | JSONB queries |
| ai_insight_strategist | strategist_pkey | id | B-tree PK | Primary key lookup |
| ai_insight_strategist | strategist_user_id_idx | user_id | B-tree FK | Data isolation filter |
| ai_insight_strategist | strategist_created_at_idx | created_at DESC | B-tree | Latest insights |
| ai_insight_strategist | strategist_expires_at_idx | expires_at | B-tree | Cleanup expired insights |
| ai_insight_strategist | strategist_affected_tasks_idx | affected_task_ids | GIN | JSONB array queries |
| ai_insight_timekeeper | timekeeper_pkey | id | B-tree PK | Primary key lookup |
| ai_insight_timekeeper | timekeeper_user_id_idx | user_id | B-tree FK | Data isolation filter |
| ai_insight_timekeeper | timekeeper_created_at_idx | created_at DESC | B-tree | Latest insights |
| ai_insight_timekeeper | timekeeper_expires_at_idx | expires_at | B-tree | Cleanup expired insights |
| ai_insight_timekeeper | timekeeper_schedule_blocks_idx | schedule_blocks | GIN | JSONB queries |
| ai_insight_timekeeper | timekeeper_affected_tasks_idx | affected_task_ids | GIN | JSONB array queries |

### Query Patterns and Index Usage

#### Pattern 1: User Authentication

```sql
-- Query: Login lookup by email
SELECT id, email, hashed_password, is_active
FROM users
WHERE email = 'student@example.com';

-- Index: users_email_idx (B-tree UNIQUE)
-- Performance: O(log n) lookup, typically <5ms for millions of users
```

#### Pattern 2: User's Task List

```sql
-- Query: Get all active tasks for user ordered by priority and due date
SELECT * FROM tasks
WHERE user_id = '550e8400-e29b-41d4-a716-446655440000'
  AND completed = FALSE
ORDER BY priority DESC, due_date ASC;

-- Index: tasks_user_priority_idx (user_id, priority, due_date)
-- Performance: Index-only scan, O(log n + k) where k is result set size
```

#### Pattern 3: Upcoming Deadlines

```sql
-- Query: Get tasks due within next 24 hours for user
SELECT * FROM tasks
WHERE user_id = '550e8400-e29b-41d4-a716-446655440000'
  AND due_date BETWEEN NOW() AND NOW() + INTERVAL '24 hours'
  AND completed = FALSE;

-- Index: tasks_user_due_date_idx (user_id, due_date)
-- Performance: Range scan on composite index, optimal for date filtering
```

#### Pattern 4: Activity Stream

```sql
-- Query: Get user's recent activity (last 7 days)
SELECT * FROM activity_stream_entries
WHERE user_id = '550e8400-e29b-41d4-a716-446655440000'
  AND created_at >= NOW() - INTERVAL '7 days'
ORDER BY created_at DESC
LIMIT 50;

-- Index: activity_user_created_idx (user_id, created_at DESC)
-- Performance: Index-only scan with LIMIT, optimal for pagination
```

#### Pattern 5: Latest AI Insights

```sql
-- Query: Get most recent non-expired Strategist insight
SELECT * FROM ai_insight_strategist
WHERE user_id = '550e8400-e29b-41d4-a716-446655440000'
  AND expires_at > NOW()
ORDER BY created_at DESC
LIMIT 1;

-- Index: strategist_user_id_idx + strategist_created_at_idx
-- Performance: Covered by composite index scan
```

### Neon PostgreSQL Specific Optimizations

#### Connection Pooling

Use Neon's serverless driver with connection pooling to minimize cold start latency:

```python
# Database URL format for Neon with pooling
DATABASE_URL = "postgresql://user:password@ep-cool-name-123456.us-east-2.aws.neon.tech/studyflow?sslmode=require&pgbouncer=true"

# SQLModel engine configuration
engine = create_engine(
    DATABASE_URL,
    pool_size=5,           # Connection pool size (Neon recommends 5-10)
    max_overflow=10,       # Max connections beyond pool_size
    pool_pre_ping=True,    # Verify connections before use
    pool_recycle=3600,     # Recycle connections after 1 hour
    echo=False             # Disable SQL logging in production
)
```

#### Database Branching

Leverage Neon's branching feature for development and testing:

- **Production Branch**: `main` - Live user data
- **Staging Branch**: `staging` - Pre-production testing with production schema
- **Development Branch**: `dev` - Local development with test data
- **PR Preview Branches**: `pr-<number>` - Isolated environments for each pull request

#### Autoscaling and Compute Sizing

- **Development**: 0.25 vCPU, 1 GB RAM (scales to zero when inactive)
- **Staging**: 0.5 vCPU, 2 GB RAM
- **Production**: 1 vCPU, 4 GB RAM with autoscaling enabled (up to 4 vCPU during peak load)

#### Regional Deployment

- **Primary Region**: `us-east-2` (Ohio) - Lowest latency for North American students
- **Read Replicas**: Add read replicas in `eu-central-1` (Frankfurt) if European users >20%

---

## Data Migration and Seeding

### Migration Strategy

Use Alembic (SQLModel's migration tool) for schema versioning:

```bash
# Generate initial migration
alembic revision --autogenerate -m "Initial schema: users, tasks, courses, activity, AI insights"

# Apply migration to Neon database
alembic upgrade head

# Rollback migration if needed
alembic downgrade -1
```

### Seed Data for Development

Create seed script to populate development database with test data:

```python
# seed.py - Development seed data
def seed_dev_data(db: Session):
    # Create test user
    user = User(
        email="test@studyflow.dev",
        hashed_password=get_password_hash("TestPass123!"),
        is_active=True,
        is_verified=True
    )
    db.add(user)
    db.commit()

    # Create sample courses
    courses = [
        Course(user_id=user.id, name="Calculus I", color_hex="#3B82F6"),
        Course(user_id=user.id, name="World History", color_hex="#10B981"),
        Course(user_id=user.id, name="Chemistry", color_hex="#F59E0B"),
    ]
    db.add_all(courses)
    db.commit()

    # Create sample tasks
    tasks = [
        Task(
            user_id=user.id,
            course_id=courses[0].id,
            title="Complete Problem Set 5",
            description="Solve integration problems 1-20",
            due_date=datetime.now() + timedelta(days=2),
            priority="high",
            estimated_minutes=120,
            importance=4
        ),
        # ... more tasks
    ]
    db.add_all(tasks)
    db.commit()
```

---

## Data Integrity and Constraints

### Database-Level Constraints

All constraints enforced at database level for maximum data integrity:

1. **Primary Keys**: UUID v4 for all tables (distributed system compatibility)
2. **Foreign Keys**: ON DELETE CASCADE for owned resources, ON DELETE SET NULL for optional references
3. **Unique Constraints**: Email uniqueness, course name uniqueness per user
4. **Check Constraints**: Positive integers, valid enum values, hex color format
5. **Not Null Constraints**: Required fields cannot be null

### Application-Level Validation

SQLModel (Pydantic) validators ensure data quality before database writes:

```python
from sqlmodel import Field, SQLModel, validator
import re

class User(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(max_length=255, unique=True, index=True)
    hashed_password: str = Field(max_length=255)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @validator('email')
    def validate_email(cls, v):
        v = v.lower().strip()  # Normalize
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, v):
            raise ValueError('Invalid email format')
        return v

class Task(SQLModel, table=True):
    # ... fields ...

    @validator('priority')
    def validate_priority(cls, v):
        allowed = ['high', 'medium', 'low']
        if v.lower() not in allowed:
            raise ValueError(f'Priority must be one of {allowed}')
        return v.lower()

    @validator('estimated_minutes')
    def validate_estimated_minutes(cls, v):
        if v is not None and (v <= 0 or v > 10080):
            raise ValueError('Estimated minutes must be between 1 and 10080 (1 week)')
        return v
```

---

## Security Considerations

### Password Security

- **Hashing Algorithm**: Bcrypt with cost factor 12 (2^12 iterations = ~250ms per hash)
- **Never log or expose**: `hashed_password` field never returned in API responses
- **Password validation**: Enforce complexity before hashing (uppercase, lowercase, digit, special char, min 8 chars)

### SQL Injection Prevention

- **Parameterized Queries**: SQLModel/SQLAlchemy uses parameterized queries automatically
- **ORM Usage**: Never construct raw SQL strings with user input
- **Input Validation**: Validate and sanitize all user inputs before database operations

### Data Leakage Prevention

- **Error Messages**: Return generic 404 errors for both "not found" and "unauthorized" to prevent user enumeration
- **API Responses**: Exclude sensitive fields (`hashed_password`, internal IDs) from JSON responses
- **Logging**: Never log passwords, tokens, or sensitive user data

### GDPR Compliance

- **Right to Access**: Endpoint to export all user data in JSON format
- **Right to Deletion**: Hard delete endpoint that removes user and all owned data (CASCADE DELETE)
- **Data Retention**: Archive activity stream entries older than 90 days
- **Consent**: Track user consent for data processing (future phase)

---

## Future Schema Extensions

### Phase 2: Email Verification

Add email verification tokens and flow:

```sql
CREATE TABLE email_verification_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(64) NOT NULL UNIQUE,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
```

### Phase 3: Password Reset

Add password reset tokens:

```sql
CREATE TABLE password_reset_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(64) NOT NULL UNIQUE,
    expires_at TIMESTAMP NOT NULL,
    used BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
```

### Phase 4: Additional AI Agents

Extend AI insights for Prioritizer, Coach, Reminder, and Educator agents:

```sql
CREATE TABLE ai_insight_coach (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    coaching_message TEXT NOT NULL,
    motivation_type VARCHAR(50) NOT NULL,
    affected_task_ids JSONB NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL
);
```

### Phase 5: Collaboration

Add task sharing and team workspaces:

```sql
CREATE TABLE teams (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    created_by UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE team_members (
    team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL, -- 'owner', 'admin', 'member'
    joined_at TIMESTAMP NOT NULL DEFAULT NOW(),
    PRIMARY KEY (team_id, user_id)
);
```

---

## Appendix: SQLModel Type Mappings

| Python Type | SQLModel Field | PostgreSQL Type | Example |
|-------------|---------------|-----------------|---------|
| UUID | `UUID` | `UUID` | `id: UUID = Field(default_factory=uuid4, primary_key=True)` |
| str | `str` | `VARCHAR(n)` | `email: str = Field(max_length=255)` |
| str (long) | `str` | `TEXT` | `description: str = Field(sa_column=Column(Text))` |
| int | `int` | `INTEGER` | `importance: int = Field(ge=1, le=5)` |
| bool | `bool` | `BOOLEAN` | `completed: bool = Field(default=False)` |
| datetime | `datetime` | `TIMESTAMP` | `created_at: datetime = Field(default_factory=datetime.utcnow)` |
| dict | `dict` | `JSONB` | `metadata: dict = Field(sa_column=Column(JSONB))` |
| Enum | `Literal['a','b']` | `VARCHAR` + Check | `priority: Literal['high','medium','low']` |

---

**Document Status**: Draft
**Last Updated**: 2025-12-16
**Next Review**: After plan.md approval
**Dependencies**: Requires spec.md approval before implementation
**Related Documents**:
- `specs/002-web-platform-migration/spec.md` (requirements source)
- `specs/002-web-platform-migration/plan.md` (architecture decisions - to be created)
