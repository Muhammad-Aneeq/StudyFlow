# API & Agent Contracts

This directory contains the authoritative design-time API contracts for the StudyFlow web platform migration. These contracts define all interfaces between client (Next.js frontend) and server (FastAPI backend), as well as inter-service contracts between AI agents.

## Contract Files

### 1. `auth-api.md` - Authentication & Session Management
Covers user registration, login, logout, and token refresh flows.

**Endpoints**:
- `POST /api/v1/auth/register` - Create new user account
- `POST /api/v1/auth/login` - Authenticate and get session tokens
- `POST /api/v1/auth/logout` - Terminate session
- `POST /api/v1/auth/refresh` - Refresh access token

**Key Features**:
- JWT tokens (15-min access, 7-day refresh)
- HTTP-only cookie storage (secure from XSS)
- Rate limiting on login attempts
- Password hashing with bcrypt/Argon2
- CORS configuration for dev and production

**Acceptance Criteria**:
- [ ] All endpoints return documented status codes and error formats
- [ ] JWT tokens validate correctly on all protected endpoints
- [ ] HTTP-only cookies set with Secure, SameSite=Strict flags
- [ ] Rate limiting prevents brute force attacks
- [ ] Token refresh extends session without re-login

---

### 2. `tasks-api.md` - Task Management
Covers CRUD operations for academic tasks with filtering, sorting, and pagination.

**Endpoints**:
- `GET /api/v1/tasks` - List user's tasks with filters and sorting
- `POST /api/v1/tasks` - Create new task
- `GET /api/v1/tasks/{id}` - Retrieve single task
- `PATCH /api/v1/tasks/{id}` - Update task (partial)
- `DELETE /api/v1/tasks/{id}` - Delete task permanently
- `POST /api/v1/tasks/{id}/complete` - Mark task as completed

**Key Features**:
- Multi-tenant data isolation (users only see own tasks)
- Flexible filtering: by course, completion status, priority
- Sorting: by due date, creation date, priority, title (ascending/descending)
- Pagination with configurable page size (5-100 results)
- Task properties: title, description, due date, course, priority, estimated time
- Automatic timestamps: created_at, updated_at, completed_at

**Acceptance Criteria**:
- [ ] All CRUD operations work with proper authorization
- [ ] Pagination returns correct total_items and has_next/has_previous
- [ ] Filtering combinations work correctly (AND logic between different fields)
- [ ] Sorting works in both ascending and descending order
- [ ] Users cannot access other users' tasks (403 Forbidden)
- [ ] Task data persists across sessions and devices
- [ ] 99.9% data durability (no data loss)

---

### 3. `courses-api.md` - Course/Subject Management
Covers CRUD operations for courses with task association and statistics.

**Endpoints**:
- `GET /api/v1/courses` - List user's courses
- `POST /api/v1/courses` - Create new course
- `GET /api/v1/courses/{id}` - Retrieve single course with stats
- `PATCH /api/v1/courses/{id}` - Update course
- `DELETE /api/v1/courses/{id}` - Delete course (with cascade option)
- `GET /api/v1/courses/{id}/tasks` - Get all tasks for a course

**Key Features**:
- Course properties: name, color, description
- Color coding for visual organization (predefined palette + custom hex)
- Unique course names per user
- Task count and statistics: completed/pending count, overdue count, total hours
- Cascade delete option: delete all associated tasks or prevent deletion
- Course filtering and pagination

**Acceptance Criteria**:
- [ ] All course CRUD operations work correctly
- [ ] Color palette provides accessible contrast ratios
- [ ] Duplicate course names prevented (per user)
- [ ] Task count and stats calculate correctly
- [ ] Cascade delete removes all associated tasks
- [ ] Course filters in task list work properly
- [ ] Users cannot access other users' courses

---

### 4. `ai-agents.md` - AI Agent Service Contracts
Covers internal backend services for Strategist (priority analysis) and Timekeeper (schedule optimization).

**Agents**:

#### Strategist: Priority Analysis
- **Input**: List of tasks, courses, user preferences
- **Output**: Priority recommendations with urgency/importance/difficulty scores
- **Processing**: Analyzes deadlines, workload distribution, course balance
- **Triggers**: Manual analysis, task changes, scheduled (6-hour intervals)
- **Performance**: <2 seconds for typical workload (50 tasks)

#### Timekeeper: Schedule Optimization
- **Input**: Tasks, Strategist insights, availability windows, preferences
- **Output**: Schedule suggestions with time blocks and feasibility scoring
- **Processing**: Backfill scheduling algorithm, conflict detection, load balancing
- **Triggers**: On demand, after Strategist analysis, when urgent task added
- **Performance**: <10 seconds for typical workload

**Key Features**:
- Async processing (non-blocking)
- Activity stream logging (users see AI actions)
- Inter-agent flow (Strategist → Timekeeper)
- Feasibility scoring (can user complete all tasks?)
- Conflict detection and mitigation suggestions
- Caching (1-hour TTL unless task data changes)

**Acceptance Criteria**:
- [ ] Strategist generates valid priority recommendations
- [ ] Timekeeper creates realistic schedules
- [ ] Both agents handle edge cases (no tasks, impossible deadline)
- [ ] Activity stream updates correctly after agent runs
- [ ] Agents process asynchronously without blocking UI
- [ ] Results cached and reused appropriately

---

## Design Principles

### Data Isolation (Multi-Tenant)
- Every endpoint validates user ownership of accessed data
- SQL queries filtered by `user_id`
- Cross-user data access returns 403 Forbidden
- No shared state between user sessions

### Security
- All endpoints require JWT authentication (except `/auth/register` and `/auth/login`)
- Tokens in HTTP-only cookies (prevents JavaScript access)
- Password hashed with bcrypt (never stored plaintext)
- Rate limiting on sensitive operations
- Input validation on all requests
- SQL injection prevention via ORM/parameterized queries

### Usability
- Consistent error response format across all endpoints
- Descriptive error messages (not "500 Internal Error")
- Pagination defaults that work for most use cases
- Filtering/sorting that matches user mental models
- Partial update support (PATCH) doesn't require full object

### Performance
- Database indexes on frequently-queried fields (`user_id`, `due_date`, `course_id`)
- Pagination to prevent large result sets
- Pagination limits (max 100 per page)
- AI agents run asynchronously
- Agent results cached (1-hour TTL)
- p95 latency targets: <100ms for CRUD, <2s for Strategist, <10s for Timekeeper

### Reliability
- Graceful error handling (never expose stack traces to client)
- Transaction support for multi-step operations
- Soft deletes (future phase) for audit trail
- Database durability: 99.9% (no data loss)
- Uptime target: 99.5% during business hours

---

## Response Format Standards

### Success Response (200, 201, 204)
```json
{
  "data": { /* resource or array of resources */ },
  "pagination": { /* optional */ },
  "meta": { /* optional contextual metadata */ }
}
```

### Error Response (400, 401, 403, 404, 409, 429, 500)
```json
{
  "detail": "Human-readable error message",
  "error_code": "OPTIONAL_CODE",
  "timestamp": "2025-12-16T14:30:00Z"
}
```

### HTTP Status Codes
- **200 OK**: Successful GET or PATCH
- **201 Created**: Successful POST
- **204 No Content**: Successful DELETE
- **400 Bad Request**: Validation error, invalid parameters
- **401 Unauthorized**: Missing/invalid auth token
- **403 Forbidden**: Authenticated but no permission (wrong user's data)
- **404 Not Found**: Resource doesn't exist
- **409 Conflict**: Duplicate (email already registered, course name exists)
- **429 Too Many Requests**: Rate limited
- **500 Internal Server Error**: Server crash (rare, catch in tests)

---

## Implementation Roadmap

### Phase 1: Core API (Weeks 1-2)
- [ ] Authentication endpoints (register, login, refresh)
- [ ] Task CRUD endpoints
- [ ] Course CRUD endpoints
- [ ] Basic authorization checks
- [ ] Database schema (User, Task, Course models)

### Phase 2: Agent Integration (Weeks 3-4)
- [ ] Strategist agent implementation
- [ ] Timekeeper agent implementation
- [ ] Activity stream logging
- [ ] Agent trigger points (task changes, manual, scheduled)

### Phase 3: Polish & Testing (Weeks 5-6)
- [ ] Unit tests for all endpoints (80%+ coverage)
- [ ] Integration tests (full auth flow, agent pipeline)
- [ ] Contract tests (response schema validation)
- [ ] E2E tests (user workflows)
- [ ] Performance benchmarking
- [ ] Security review (OWASP, dependency scan)

### Phase 4: Production (Weeks 7+)
- [ ] Deployment to staging
- [ ] Load testing (100+ concurrent users)
- [ ] Security audit and penetration testing
- [ ] Documentation for mobile/web client developers
- [ ] Production deployment
- [ ] Monitoring and alerting setup

---

## Testing Checklist

### Unit Tests
- [ ] All validation rules work (email format, password strength, etc.)
- [ ] Error responses match documented format
- [ ] Pagination calculations correct
- [ ] Task filtering/sorting logic
- [ ] Priority calculation algorithm
- [ ] Schedule generation algorithm

### Integration Tests
- [ ] Full auth flow (register → login → access protected endpoint → logout)
- [ ] Task lifecycle (create → update → complete → delete)
- [ ] Course task association
- [ ] Strategist analysis triggers and output
- [ ] Timekeeper analysis with Strategist input
- [ ] Activity stream updates

### Authorization Tests
- [ ] User cannot access other user's tasks (403)
- [ ] User cannot access other user's courses (403)
- [ ] Unauthenticated requests rejected (401)
- [ ] Invalid tokens rejected (401)
- [ ] Expired tokens rejected (401, with refresh option)

### Data Integrity Tests
- [ ] Task data persists across sessions
- [ ] Task data consistent across devices
- [ ] Completion timestamp immutable
- [ ] User data isolated (SQL injection prevention)
- [ ] Concurrent writes handled correctly

### Performance Tests
- [ ] API response <200ms p95 for CRUD
- [ ] Strategist <2s for 50 tasks
- [ ] Timekeeper <10s for typical workload
- [ ] Page load <1s first paint
- [ ] 100+ concurrent users supported

### Security Tests
- [ ] Passwords hashed (never plaintext)
- [ ] Tokens in HTTP-only cookies
- [ ] Rate limiting prevents brute force
- [ ] CORS headers correct (dev/prod)
- [ ] No secrets in logs
- [ ] Input sanitization prevents XSS/injection
- [ ] HTTPS required in production

---

## Related Documents

- **Spec**: [spec.md](../spec.md) - Feature requirements and user stories
- **Plan**: [plan.md](../plan.md) - Architecture and implementation strategy
- **Constitution**: [../../.specify/memory/constitution.md](../../.specify/memory/constitution.md) - Project principles
- **Status**: [checklists/requirements.md](../checklists/requirements.md) - Feature completion tracking

---

## Questions & Clarifications

### Q: Can a user have multiple sessions simultaneously?
**A**: Yes. Each login generates independent token pair. Logout clears only current session. Device management (revoke specific device) is future phase.

### Q: What happens if user's access token expires while editing a task?
**A**: Frontend detects 401 response, requests new access token via refresh endpoint. User stays on same page. Form data preserved in browser storage.

### Q: Can tasks be shared between users?
**A**: No, out of scope for Phase 1. Each task belongs to single user. Task sharing requires permissions system (future phase).

### Q: How are overdue tasks handled?
**A**: System displays them but doesn't enforce completion. Strategist flags them as urgent. Overdue doesn't delete or hide the task.

### Q: What's the maximum number of tasks per user?
**A**: No hard limit, but performance targets assume <100 tasks. With proper pagination, supports 1000+ tasks.

### Q: Can Strategist and Timekeeper recommendations conflict?
**A**: Yes. Frontend displays both and lets user choose. Activity stream shows what changed and why.

### Q: Are agent analyses stored for audit trail?
**A**: Not in Phase 1. Analyses are computed on demand and cached. Future phase will store history for learning.

### Q: How do agents handle timezone differences?
**A**: Phase 1 assumes single timezone per user. Phase 2+ will support timezone selection and daylight savings.

---

**Version**: 1.0.0 | **Created**: 2025-12-16 | **Status**: Draft (pending implementation)
