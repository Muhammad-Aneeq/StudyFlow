# Tasks: Web Platform Migration with Multi-User Support

**Input**: Design documents from `/specs/002-web-platform-migration/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅

**Tests**: Following TDD approach per Constitution Article 3 (80%+ coverage target)

**Organization**: Tasks grouped by user story (P1-P6) to enable independent implementation and testing

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, US5, US6)
- Include exact file paths in descriptions

## Path Conventions

- Backend: `backend/app/`
- Frontend: `frontend/`
- Tests: `backend/tests/`, `frontend/__tests__/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure following plan.md specifications

- [X] T001 Create backend directory structure (backend/app/{models,schemas,repositories,services,routers}, backend/tests/{unit,integration,contract})
- [X] T002 Create frontend directory structure (frontend/{app,components,lib,types,__tests__})
- [X] T003 [P] Initialize backend Python project with UV package manager in backend/pyproject.toml
- [X] T004 [P] Initialize frontend Next.js 16 project with pnpm in frontend/package.json
- [X] T005 [P] Configure backend linting (ruff) and formatting (black) in backend/pyproject.toml
- [X] T006 [P] Configure frontend linting (ESLint) and formatting (Prettier) in frontend/.eslintrc.json
- [X] T007 [P] Setup backend environment template in backend/.env.example
- [X] T008 [P] Setup frontend environment template in frontend/.env.local.example
- [X] T009 [P] Configure Tailwind CSS in frontend/tailwind.config.ts
- [ ] T010 [P] Install shadcn/ui and initialize in frontend/components/ui/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story implementation

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Backend Foundation

- [X] T011 Setup Neon PostgreSQL connection in backend/app/database.py with SQLModel async engine
- [X] T012 Configure Alembic for database migrations in backend/alembic.ini and backend/alembic/env.py
- [X] T013 Implement base config management in backend/app/config.py (environment variables, secrets, session duration configuration)
- [X] T014 Implement JWT token utilities in backend/app/security.py (create_access_token, verify_token, hash_password, verify_password with bcrypt)
- [X] T015 Implement dependency injection helpers in backend/app/dependencies.py (get_db, get_current_user)
- [X] T016 Setup FastAPI application entry point in backend/app/main.py (CORS, middleware, health endpoint)
- [X] T017 Implement global exception handlers in backend/app/main.py (404, 403, 500, validation errors)
- [X] T018 Create base Pydantic response schemas in backend/app/schemas/__init__.py (SuccessResponse, ErrorResponse)

### Frontend Foundation

- [X] T019 Setup root layout in frontend/app/layout.tsx (Tailwind, fonts, metadata)
- [X] T020 Create landing page in frontend/app/page.tsx (public landing with login/register CTAs)
- [X] T021 Setup axios client with auth interceptor in frontend/lib/api/client.ts
- [X] T022 Create Zustand auth store in frontend/lib/stores/auth-store.ts (user state, token management)
- [X] T023 Implement auth middleware in frontend/middleware.ts (protected route checks)
- [X] T024 Create base UI components from shadcn/ui in frontend/components/ui/ (Button, Input, Card, Form)
- [X] T025 Setup global error boundary in frontend/app/error.tsx
- [X] T026 Create loading component in frontend/app/loading.tsx

### Testing Foundation

- [X] T027 [P] Setup pytest configuration in backend/pyproject.toml (pytest-asyncio, pytest-cov, test database)
- [X] T028 [P] Setup Jest configuration in frontend/jest.config.js (React Testing Library)
- [X] T029 [P] Setup Playwright for E2E tests in frontend/playwright.config.ts
- [X] T030 [P] Create test fixtures in backend/tests/conftest.py (test database, test user, test client)
- [X] T031 [P] Create test utilities in frontend/__tests__/utils/test-utils.tsx (render with providers)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Account Registration and Access (Priority: P1) 🎯 MVP

**Goal**: Enable students to create accounts, log in, maintain sessions, and access personal workspace securely

**Independent Test**: Create account via registration form, logout, login from different browser, verify session persistence and personal workspace access

### Tests for User Story 1 (TDD - Write FIRST, Ensure FAIL)

- [ ] T032 [P] [US1] Contract test for POST /api/v1/auth/register in backend/tests/contract/test_auth_contract.py (validate schema, 201 response, error cases)
- [ ] T033 [P] [US1] Contract test for POST /api/v1/auth/login in backend/tests/contract/test_auth_contract.py (validate schema, 200 response, cookie setting)
- [ ] T034 [P] [US1] Contract test for POST /api/v1/auth/logout in backend/tests/contract/test_auth_contract.py (validate 200 response, cookie clearing)
- [ ] T035 [P] [US1] Contract test for POST /api/v1/auth/refresh in backend/tests/contract/test_auth_contract.py (validate token refresh)
- [ ] T036 [P] [US1] Contract test for GET /api/v1/users/me in backend/tests/contract/test_users_contract.py (validate user profile schema)
- [ ] T037 [P] [US1] Integration test for full registration flow in backend/tests/integration/test_auth_flow.py (register → auto-login → profile)
- [ ] T038 [P] [US1] Integration test for login/logout cycle in backend/tests/integration/test_auth_flow.py (login → session → logout → session cleared)
- [ ] T039 [P] [US1] Integration test for session persistence in backend/tests/integration/test_auth_flow.py (login → close → reopen → still authenticated)
- [ ] T040 [P] [US1] E2E test for registration flow in frontend/__tests__/e2e/auth.spec.ts (fill form → submit → dashboard redirect)
- [ ] T041 [P] [US1] E2E test for login flow in frontend/__tests__/e2e/auth.spec.ts (login → verify dashboard → logout)

### Backend Implementation for User Story 1

- [ ] T042 [US1] Create User model in backend/app/models/user.py (id, email, hashed_password, is_active, is_verified, timestamps, validators)
- [ ] T043 [US1] Generate initial Alembic migration for User table in backend/alembic/versions/ (create users table with indexes)
- [ ] T044 [US1] Create auth request/response schemas in backend/app/schemas/auth.py (RegisterRequest, LoginRequest, TokenResponse, UserResponse)
- [ ] T045 [US1] Implement UserRepository in backend/app/repositories/user_repository.py (create_user, get_by_email, get_by_id, update, CRUD operations with user_id filtering)
- [ ] T046 [US1] Implement authentication router in backend/app/routers/auth.py (POST /api/v1/auth/register, /login, /logout, /refresh)
- [ ] T047 [US1] Implement users router in backend/app/routers/users.py (GET /api/v1/users/me with JWT dependency)
- [ ] T048 [US1] Add auth and users routers to main FastAPI app in backend/app/main.py
- [ ] T049 [US1] Implement password validation (8+ chars, uppercase, lowercase, digit, special) in backend/app/security.py
- [ ] T050 [US1] Implement email validation and normalization in backend/app/models/user.py validators

### Frontend Implementation for User Story 1

- [ ] T051 [P] [US1] Create registration page in frontend/app/(auth)/register/page.tsx (form with email, password, confirm password)
- [ ] T052 [P] [US1] Create login page in frontend/app/(auth)/login/page.tsx (form with email, password, remember me)
- [ ] T053 [US1] Create auth form components in frontend/components/auth/ (RegisterForm, LoginForm with React Hook Form + Zod validation)
- [ ] T054 [US1] Implement auth API functions in frontend/lib/api/auth.ts (register, login, logout, getCurrentUser)
- [ ] T055 [US1] Implement auth store actions in frontend/lib/stores/auth-store.ts (setUser, clearUser, fetchUser)
- [ ] T056 [US1] Create protected dashboard layout in frontend/app/(dashboard)/layout.tsx (auth check, sidebar, navigation)
- [ ] T057 [US1] Create empty dashboard page in frontend/app/(dashboard)/dashboard/page.tsx (welcome message, user info)
- [ ] T058 [US1] Add form validation schemas in frontend/types/auth.ts (Zod schemas matching backend Pydantic)
- [ ] T059 [US1] Implement logout button in dashboard layout navigation
- [ ] T060 [US1] Add loading and error states to auth forms

### Unit Tests for User Story 1

- [ ] T061 [P] [US1] Unit test for UserRepository in backend/tests/unit/test_user_repository.py (create, get, update operations)
- [ ] T062 [P] [US1] Unit test for password hashing in backend/tests/unit/test_security.py (hash_password, verify_password)
- [ ] T063 [P] [US1] Unit test for JWT token generation in backend/tests/unit/test_security.py (create_access_token, verify_token)
- [ ] T064 [P] [US1] Unit test for email validation in backend/tests/unit/test_user_model.py (valid/invalid formats)
- [ ] T065 [P] [US1] Unit test for RegisterForm component in frontend/__tests__/unit/components/auth/RegisterForm.test.tsx
- [ ] T066 [P] [US1] Unit test for LoginForm component in frontend/__tests__/unit/components/auth/LoginForm.test.tsx
- [ ] T067 [P] [US1] Unit test for auth store in frontend/__tests__/unit/stores/auth-store.test.ts

**Checkpoint**: User Story 1 complete - students can register, login, maintain sessions, access dashboard

---

## Phase 4: User Story 2 - Task Management in Personal Workspace (Priority: P2)

**Goal**: Enable logged-in students to create, view, update, delete tasks with permanent storage across devices

**Independent Test**: Login, create multiple tasks with different attributes, logout, login from different device, verify all tasks persist correctly

### Tests for User Story 2 (TDD - Write FIRST, Ensure FAIL)

- [ ] T068 [P] [US2] Contract test for GET /api/v1/tasks in backend/tests/contract/test_tasks_contract.py (list, filtering, sorting, pagination)
- [ ] T069 [P] [US2] Contract test for POST /api/v1/tasks in backend/tests/contract/test_tasks_contract.py (create task, validation)
- [ ] T070 [P] [US2] Contract test for GET /api/v1/tasks/{id} in backend/tests/contract/test_tasks_contract.py (retrieve single task)
- [ ] T071 [P] [US2] Contract test for PATCH /api/v1/tasks/{id} in backend/tests/contract/test_tasks_contract.py (update task fields)
- [ ] T072 [P] [US2] Contract test for DELETE /api/v1/tasks/{id} in backend/tests/contract/test_tasks_contract.py (delete task)
- [ ] T073 [P] [US2] Contract test for POST /api/v1/tasks/{id}/complete in backend/tests/contract/test_tasks_contract.py (mark complete)
- [ ] T074 [P] [US2] Integration test for task CRUD cycle in backend/tests/integration/test_task_flow.py (create → read → update → delete)
- [ ] T075 [P] [US2] Integration test for cross-device persistence in backend/tests/integration/test_task_flow.py (create on session1 → read on session2)
- [ ] T076 [P] [US2] Integration test for data isolation in backend/tests/integration/test_task_flow.py (user1 cannot access user2 tasks)
- [ ] T077 [P] [US2] E2E test for task creation in frontend/__tests__/e2e/tasks.spec.ts (fill form → submit → verify in list)
- [ ] T078 [P] [US2] E2E test for task editing in frontend/__tests__/e2e/tasks.spec.ts (click edit → modify → save → verify changes)
- [ ] T079 [P] [US2] E2E test for task deletion in frontend/__tests__/e2e/tasks.spec.ts (click delete → confirm → verify removed)

### Backend Implementation for User Story 2

- [ ] T080 [P] [US2] Create Task model in backend/app/models/task.py (id, user_id, course_id, title, description, due_date, priority, estimated_minutes, importance, completed, timestamps, validators)
- [ ] T081 [P] [US2] Create Course model in backend/app/models/course.py (id, user_id, name, color_hex, timestamps, validators)
- [ ] T082 [US2] Generate Alembic migration for Task and Course tables in backend/alembic/versions/ (with foreign keys, indexes, constraints)
- [ ] T083 [P] [US2] Create task request/response schemas in backend/app/schemas/task.py (TaskCreate, TaskUpdate, TaskResponse, TaskListResponse)
- [ ] T084 [P] [US2] Create course request/response schemas in backend/app/schemas/course.py (CourseCreate, CourseUpdate, CourseResponse)
- [ ] T085 [US2] Implement TaskRepository in backend/app/repositories/task_repository.py (CRUD with user_id filtering, get_by_user, get_by_course, filtering, sorting, pagination)
- [ ] T086 [US2] Implement CourseRepository in backend/app/repositories/course_repository.py (CRUD with user_id filtering, get_by_user)
- [ ] T087 [US2] Implement tasks router in backend/app/routers/tasks.py (GET /api/v1/tasks, POST, GET /{id}, PATCH /{id}, DELETE /{id}, POST /{id}/complete)
- [ ] T088 [US2] Implement courses router in backend/app/routers/courses.py (GET /api/v1/courses, POST, GET /{id}, PATCH /{id}, DELETE /{id}, GET /{id}/tasks)
- [ ] T089 [US2] Add tasks and courses routers to main FastAPI app in backend/app/main.py
- [ ] T090 [US2] Implement authorization checks in task/course routers (verify user_id matches current_user)
- [ ] T091 [US2] Implement query filtering logic (by course, priority, completed status, due date range) in backend/app/routers/tasks.py
- [ ] T092 [US2] Implement sorting logic (by due_date, priority, created_at) in backend/app/routers/tasks.py
- [ ] T093 [US2] Implement pagination logic (page, page_size, total count) in backend/app/routers/tasks.py

### Frontend Implementation for User Story 2

- [ ] T094 [P] [US2] Create tasks page in frontend/app/(dashboard)/tasks/page.tsx (task list with filters, create button)
- [ ] T095 [P] [US2] Create courses page in frontend/app/(dashboard)/courses/page.tsx (course list, create button)
- [ ] T096 [P] [US2] Create TaskList component in frontend/components/tasks/TaskList.tsx (display tasks with course grouping, color-coded priorities)
- [ ] T097 [P] [US2] Create TaskCard component in frontend/components/tasks/TaskCard.tsx (task item with title, due date, priority badge, actions)
- [ ] T098 [P] [US2] Create TaskForm component in frontend/components/tasks/TaskForm.tsx (create/edit form with React Hook Form + Zod)
- [ ] T099 [P] [US2] Create CourseForm component in frontend/components/courses/CourseForm.tsx (create/edit form with color picker)
- [ ] T100 [US2] Create task modal dialog in frontend/components/tasks/TaskDialog.tsx (create/edit modal wrapper)
- [ ] T101 [US2] Create delete confirmation dialog in frontend/components/tasks/DeleteTaskDialog.tsx
- [ ] T102 [US2] Implement task API functions in frontend/lib/api/tasks.ts (getTasks, createTask, updateTask, deleteTask, completeTask)
- [ ] T103 [US2] Implement course API functions in frontend/lib/api/courses.ts (getCourses, createCourse, updateCourse, deleteCourse)
- [ ] T104 [US2] Create task filtering UI in frontend/components/tasks/TaskFilters.tsx (filter by course, priority, completion status)
- [ ] T105 [US2] Create task sorting UI in frontend/components/tasks/TaskSorting.tsx (sort by due date, priority, created date)
- [ ] T106 [US2] Add TypeScript types in frontend/types/task.ts and frontend/types/course.ts (matching backend schemas)
- [ ] T107 [US2] Implement optimistic UI updates for task operations
- [ ] T108 [US2] Add empty state for task list (no tasks created yet)

### Unit Tests for User Story 2

- [ ] T109 [P] [US2] Unit test for TaskRepository in backend/tests/unit/test_task_repository.py (CRUD, filtering, sorting)
- [ ] T110 [P] [US2] Unit test for CourseRepository in backend/tests/unit/test_course_repository.py (CRUD operations)
- [ ] T111 [P] [US2] Unit test for Task model validators in backend/tests/unit/test_task_model.py (priority, importance, estimated_minutes)
- [ ] T112 [P] [US2] Unit test for Course model validators in backend/tests/unit/test_course_model.py (color_hex, name uniqueness)
- [ ] T113 [P] [US2] Unit test for TaskList component in frontend/__tests__/unit/components/tasks/TaskList.test.tsx
- [ ] T114 [P] [US2] Unit test for TaskForm component in frontend/__tests__/unit/components/tasks/TaskForm.test.tsx
- [ ] T115 [P] [US2] Unit test for CourseForm component in frontend/__tests__/unit/components/courses/CourseForm.test.tsx

**Checkpoint**: User Story 2 complete - students can fully manage tasks with persistent storage

---

## Phase 5: User Story 5 - Responsive Multi-Device Experience (Priority: P2)

**Goal**: Ensure seamless responsive interface across desktop, tablet, mobile with touch-friendly controls

**Independent Test**: Access platform from desktop (1920x1080), tablet (768x1024), mobile (375x667), verify layouts adapt and touch controls work

**Note**: This phase enhances US1 and US2 with responsive design, so it's implemented after core functionality exists

### Tests for User Story 5 (TDD - Write FIRST, Ensure FAIL)

- [ ] T116 [P] [US5] E2E test for desktop layout in frontend/__tests__/e2e/responsive.spec.ts (verify multi-column, sidebar)
- [ ] T117 [P] [US5] E2E test for mobile layout in frontend/__tests__/e2e/responsive.spec.ts (verify single-column, touch targets)
- [ ] T118 [P] [US5] E2E test for tablet orientation in frontend/__tests__/e2e/responsive.spec.ts (portrait/landscape transitions)
- [ ] T119 [P] [US5] Visual regression test for responsive breakpoints in frontend/__tests__/e2e/visual-regression.spec.ts

### Frontend Implementation for User Story 5

- [ ] T120 [P] [US5] Add responsive breakpoints to Tailwind config in frontend/tailwind.config.ts (sm: 640px, md: 768px, lg: 1024px, xl: 1280px, 2xl: 1536px)
- [ ] T121 [P] [US5] Make dashboard layout responsive in frontend/app/(dashboard)/layout.tsx (sidebar collapses to hamburger menu on mobile)
- [ ] T122 [P] [US5] Make task list responsive in frontend/components/tasks/TaskList.tsx (grid → list on mobile)
- [ ] T123 [P] [US5] Make task cards responsive in frontend/components/tasks/TaskCard.tsx (compact on mobile, full on desktop)
- [ ] T124 [P] [US5] Make forms responsive in frontend/components/tasks/TaskForm.tsx and CourseForm.tsx (stack inputs on mobile)
- [ ] T125 [US5] Implement mobile navigation menu in frontend/components/layout/MobileNav.tsx (hamburger menu with slide-out drawer)
- [ ] T126 [US5] Add touch-friendly button sizes (min 44x44px) in frontend/components/ui/Button.tsx
- [ ] T127 [US5] Implement swipe gestures for mobile task actions in frontend/components/tasks/TaskCard.tsx
- [ ] T128 [US5] Optimize modal dialogs for mobile in frontend/components/tasks/TaskDialog.tsx (full-screen on small screens)
- [ ] T129 [US5] Add viewport meta tag in frontend/app/layout.tsx (width=device-width, initial-scale=1)
- [ ] T130 [US5] Test and fix layout issues across all breakpoints (320px, 375px, 768px, 1024px, 1920px)

**Checkpoint**: User Story 5 complete - platform works seamlessly across all device sizes

---

## Phase 6: User Story 3 - AI Strategist Priority Recommendations (Priority: P3)

**Goal**: Display intelligent priority analysis from The Strategist AI agent based on urgency, importance, workload

**Independent Test**: Login with multiple tasks having varying due dates/priorities, verify Strategist displays recommendations with clear reasoning

### Tests for User Story 3 (TDD - Write FIRST, Ensure FAIL)

- [ ] T131 [P] [US3] Unit test for Strategist priority calculation in backend/tests/unit/test_strategist_service.py (urgency 40%, importance 30%, difficulty 20%, workload 10%)
- [ ] T132 [P] [US3] Unit test for Strategist reasoning generation in backend/tests/unit/test_strategist_service.py
- [ ] T133 [P] [US3] Integration test for Strategist analysis flow in backend/tests/integration/test_strategist_flow.py (create tasks → analyze → verify recommendations)
- [ ] T134 [P] [US3] Integration test for Strategist auto-update in backend/tests/integration/test_strategist_flow.py (deadline approaches → priorities recalculated)

### Backend Implementation for User Story 3

- [ ] T135 [P] [US3] Create AIInsightStrategist model in backend/app/models/ai_insight_strategist.py (id, user_id, recommended_priority, reasoning, affected_task_ids, created_at, expires_at)
- [ ] T136 [US3] Generate Alembic migration for AIInsightStrategist table in backend/alembic/versions/
- [ ] T137 [US3] Create Strategist insight schemas in backend/app/schemas/ai_insight.py (StrategistInsightResponse, PriorityRecommendation)
- [ ] T138 [US3] Implement StrategistService in backend/app/services/strategist.py (analyze_tasks, calculate_priority_scores, generate_reasoning, create_insight)
- [ ] T139 [US3] Port Phase 1 Strategist logic to backend/app/services/strategist.py (preserve existing algorithm)
- [ ] T140 [US3] Implement urgency calculation (40% weight) in backend/app/services/strategist.py (days until due date)
- [ ] T141 [US3] Implement importance calculation (30% weight) in backend/app/services/strategist.py (user-defined importance field)
- [ ] T142 [US3] Implement difficulty calculation (20% weight) in backend/app/services/strategist.py (estimated_minutes proxy)
- [ ] T143 [US3] Implement workload distribution calculation (10% weight) in backend/app/services/strategist.py (course balance)
- [ ] T144 [US3] Implement insight expiration logic (24 hours) in backend/app/services/strategist.py
- [ ] T145 [US3] Add GET /api/v1/ai/strategist/insights endpoint in backend/app/routers/ai_agents.py (get latest non-expired insight)
- [ ] T146 [US3] Add POST /api/v1/ai/strategist/analyze endpoint in backend/app/routers/ai_agents.py (trigger manual analysis)
- [ ] T147 [US3] Implement automatic Strategist analysis triggers (new task, task update, deadline approaching)

### Frontend Implementation for User Story 3

- [ ] T148 [P] [US3] Create StrategistInsights component in frontend/components/ai/StrategistInsights.tsx (display priority recommendations)
- [ ] T149 [P] [US3] Create PriorityRecommendation component in frontend/components/ai/PriorityRecommendation.tsx (individual recommendation with reasoning)
- [ ] T150 [US3] Add Strategist section to dashboard in frontend/app/(dashboard)/dashboard/page.tsx
- [ ] T151 [US3] Implement Strategist API functions in frontend/lib/api/ai-agents.ts (getStrategistInsights, triggerAnalysis)
- [ ] T152 [US3] Add TypeScript types for Strategist in frontend/types/ai-insight.ts
- [ ] T153 [US3] Display Strategist confidence score in StrategistInsights component
- [ ] T154 [US3] Add manual "Analyze Now" button to trigger Strategist analysis
- [ ] T155 [US3] Show loading state during Strategist analysis (<2s target)
- [ ] T156 [US3] Display Strategist reasoning explanations with affected task links

### Unit Tests for User Story 3

- [ ] T157 [P] [US3] Unit test for urgency calculation in backend/tests/unit/test_strategist_service.py
- [ ] T158 [P] [US3] Unit test for importance calculation in backend/tests/unit/test_strategist_service.py
- [ ] T159 [P] [US3] Unit test for workload distribution in backend/tests/unit/test_strategist_service.py
- [ ] T160 [P] [US3] Unit test for StrategistInsights component in frontend/__tests__/unit/components/ai/StrategistInsights.test.tsx

**Checkpoint**: User Story 3 complete - Strategist provides intelligent priority recommendations

---

## Phase 7: User Story 4 - AI Timekeeper Schedule Optimization (Priority: P4)

**Goal**: Provide proactive scheduling suggestions based on tasks, due dates, estimated effort, and availability

**Independent Test**: Create tasks with various due dates/time estimates, verify Timekeeper suggests specific time slots based on urgency and workload distribution

### Tests for User Story 4 (TDD - Write FIRST, Ensure FAIL)

- [ ] T161 [P] [US4] Unit test for Timekeeper schedule generation in backend/tests/unit/test_timekeeper_service.py (backfill algorithm)
- [ ] T162 [P] [US4] Unit test for Timekeeper workload balancing in backend/tests/unit/test_timekeeper_service.py (avoid cramming)
- [ ] T163 [P] [US4] Integration test for Timekeeper schedule flow in backend/tests/integration/test_timekeeper_flow.py (create tasks → generate schedule → verify blocks)
- [ ] T164 [P] [US4] Integration test for Timekeeper auto-adjustment in backend/tests/integration/test_timekeeper_flow.py (new urgent task → schedule adjusted)

### Backend Implementation for User Story 4

- [ ] T165 [P] [US4] Create AIInsightTimekeeper model in backend/app/models/ai_insight_timekeeper.py (id, user_id, schedule_blocks, reasoning, affected_task_ids, created_at, expires_at)
- [ ] T166 [US4] Generate Alembic migration for AIInsightTimekeeper table in backend/alembic/versions/
- [ ] T167 [US4] Create Timekeeper insight schemas in backend/app/schemas/ai_insight.py (TimekeeperInsightResponse, ScheduleBlock)
- [ ] T168 [US4] Implement TimekeeperService in backend/app/services/timekeeper.py (generate_schedule, create_time_blocks, validate_no_overlap, create_insight)
- [ ] T169 [US4] Implement backfill scheduling algorithm in backend/app/services/timekeeper.py (prioritize by due date, fill earliest available slots)
- [ ] T170 [US4] Implement workload distribution logic in backend/app/services/timekeeper.py (spread tasks evenly, avoid cramming)
- [ ] T171 [US4] Implement break management in backend/app/services/timekeeper.py (add 15-min breaks between blocks)
- [ ] T172 [US4] Implement time block conflict detection in backend/app/services/timekeeper.py
- [ ] T173 [US4] Implement insight expiration logic (24 hours) in backend/app/services/timekeeper.py
- [ ] T174 [US4] Add GET /api/v1/ai/timekeeper/insights endpoint in backend/app/routers/ai_agents.py (get latest schedule)
- [ ] T175 [US4] Add POST /api/v1/ai/timekeeper/schedule endpoint in backend/app/routers/ai_agents.py (trigger schedule generation)
- [ ] T176 [US4] Implement automatic Timekeeper triggers (new task, priority change, task completion)

### Frontend Implementation for User Story 4

- [ ] T177 [P] [US4] Create TimekeeperSchedule component in frontend/components/ai/TimekeeperSchedule.tsx (display time blocks)
- [ ] T178 [P] [US4] Create ScheduleBlock component in frontend/components/ai/ScheduleBlock.tsx (individual time block with task details)
- [ ] T179 [US4] Add Timekeeper section to dashboard in frontend/app/(dashboard)/dashboard/page.tsx
- [ ] T180 [US4] Implement Timekeeper API functions in frontend/lib/api/ai-agents.ts (getTimekeeperInsights, generateSchedule)
- [ ] T181 [US4] Add TypeScript types for Timekeeper in frontend/types/ai-insight.ts
- [ ] T182 [US4] Display schedule in timeline/calendar view in TimekeeperSchedule component
- [ ] T183 [US4] Add manual "Generate Schedule" button to trigger Timekeeper
- [ ] T184 [US4] Show loading state during Timekeeper processing (<10s target)
- [ ] T185 [US4] Display Timekeeper reasoning explanations for schedule decisions

### Unit Tests for User Story 4

- [ ] T186 [P] [US4] Unit test for backfill algorithm in backend/tests/unit/test_timekeeper_service.py
- [ ] T187 [P] [US4] Unit test for workload balancing in backend/tests/unit/test_timekeeper_service.py
- [ ] T188 [P] [US4] Unit test for conflict detection in backend/tests/unit/test_timekeeper_service.py
- [ ] T189 [P] [US4] Unit test for TimekeeperSchedule component in frontend/__tests__/unit/components/ai/TimekeeperSchedule.test.tsx

**Checkpoint**: User Story 4 complete - Timekeeper provides intelligent schedule optimization

---

## Phase 8: User Story 6 - AI Activity Stream and Transparency (Priority: P5)

**Goal**: Display live activity stream showing recent AI actions, insights, and system events with timestamps and explanations

**Independent Test**: Perform actions triggering AI analysis (add tasks, approaching deadlines), verify activity stream displays timestamped entries with clear explanations

### Tests for User Story 6 (TDD - Write FIRST, Ensure FAIL)

- [ ] T190 [P] [US6] Unit test for activity stream entry creation in backend/tests/unit/test_activity_stream.py (various event types)
- [ ] T191 [P] [US6] Integration test for activity stream flow in backend/tests/integration/test_activity_stream_flow.py (task created → entry logged)
- [ ] T192 [P] [US6] Integration test for AI activity logging in backend/tests/integration/test_activity_stream_flow.py (Strategist analysis → activity entry)

### Backend Implementation for User Story 6

- [ ] T193 [P] [US6] Create ActivityStreamEntry model in backend/app/models/activity_stream_entry.py (id, user_id, task_id, event_type, description, metadata, created_at)
- [ ] T194 [US6] Generate Alembic migration for ActivityStreamEntry table in backend/alembic/versions/
- [ ] T195 [US6] Create activity stream schemas in backend/app/schemas/activity_stream.py (ActivityEntryResponse, ActivityListResponse)
- [ ] T196 [US6] Implement ActivityStreamRepository in backend/app/repositories/activity_stream_repository.py (create_entry, get_by_user, get_recent)
- [ ] T197 [US6] Add GET /api/v1/activity endpoint in backend/app/routers/activity.py (get user's recent activity, last 7 days default)
- [ ] T198 [US6] Implement activity logging for task events in backend/app/routers/tasks.py (task_created, task_updated, task_completed, task_deleted)
- [ ] T199 [US6] Implement activity logging for Strategist in backend/app/services/strategist.py (strategist_analysis event)
- [ ] T200 [US6] Implement activity logging for Timekeeper in backend/app/services/timekeeper.py (timekeeper_schedule event)
- [ ] T201 [US6] Implement deadline reminder logic in backend/app/services/ (deadline_reminder event for tasks within 24 hours)
- [ ] T202 [US6] Implement overdue alert logic in backend/app/services/ (overdue_alert event for past-due tasks)
- [ ] T203 [US6] Implement event type enum validation in backend/app/models/activity_stream_entry.py

### Frontend Implementation for User Story 6

- [ ] T204 [P] [US6] Create ActivityStream component in frontend/components/activity/ActivityStream.tsx (chronological list of events)
- [ ] T205 [P] [US6] Create ActivityEntry component in frontend/components/activity/ActivityEntry.tsx (individual entry with icon, description, timestamp)
- [ ] T206 [US6] Add Activity Stream section to dashboard in frontend/app/(dashboard)/dashboard/page.tsx
- [ ] T207 [US6] Implement activity API functions in frontend/lib/api/activity.ts (getActivityStream)
- [ ] T208 [US6] Add TypeScript types for activity in frontend/types/activity.ts
- [ ] T209 [US6] Display activity entries with appropriate icons for each event type
- [ ] T210 [US6] Make activity entries clickable (navigate to related task if applicable)
- [ ] T211 [US6] Add date grouping in activity stream (Today, Yesterday, This Week)
- [ ] T212 [US6] Implement auto-refresh for activity stream (every 30 seconds)

### Unit Tests for User Story 6

- [ ] T213 [P] [US6] Unit test for ActivityStreamRepository in backend/tests/unit/test_activity_stream_repository.py
- [ ] T214 [P] [US6] Unit test for activity entry metadata structure in backend/tests/unit/test_activity_stream.py
- [ ] T215 [P] [US6] Unit test for ActivityStream component in frontend/__tests__/unit/components/activity/ActivityStream.test.tsx

**Checkpoint**: User Story 6 complete - activity stream provides full transparency into AI actions

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements affecting multiple user stories, performance, security, documentation

- [ ] T216 [P] Create backend README in backend/README.md (setup instructions, API documentation, environment variables)
- [ ] T217 [P] Create frontend README in frontend/README.md (setup instructions, component structure, development workflow)
- [ ] T218 [P] Add API documentation with FastAPI auto-generated docs at /docs endpoint
- [ ] T219 [P] Implement request logging middleware in backend/app/main.py (log all requests with user_id, endpoint, status, duration)
- [ ] T220 [P] Implement rate limiting middleware in backend/app/main.py (5 failed auth attempts = 15 min lockout)
- [ ] T221 [P] Add CORS configuration for production domains in backend/app/main.py
- [ ] T222 [P] Implement database query performance logging in backend/app/database.py (log slow queries >100ms)
- [ ] T223 [P] Add database connection health check endpoint GET /health in backend/app/main.py
- [ ] T224 [P] Implement graceful error messages for all API errors in backend/app/main.py
- [ ] T225 [P] Add frontend error tracking (Sentry or similar) in frontend/app/error.tsx
- [ ] T226 [P] Implement toast notifications for user actions in frontend/components/ui/Toast.tsx
- [ ] T227 [P] Add loading skeletons for all data fetching in frontend/components/ui/Skeleton.tsx
- [ ] T228 [P] Optimize bundle size (code splitting, lazy loading) in frontend/next.config.js
- [ ] T229 [P] Add meta tags for SEO in frontend/app/layout.tsx
- [ ] T230 [P] Implement form data recovery on session expiration in frontend/lib/utils/form-recovery.ts
- [ ] T231 [P] Create database cleanup job for expired AI insights in backend/app/services/cleanup.py
- [ ] T232 Run full test suite and ensure 80%+ coverage (backend pytest, frontend Jest)
- [ ] T233 Run E2E tests with Playwright across all user stories
- [ ] T234 Validate quickstart.md instructions (setup from scratch, verify all steps work)
- [ ] T235 Perform security audit (SQL injection, XSS, CSRF, JWT validation)
- [ ] T236 Perform performance testing (100 concurrent users, <200ms p95 API response)
- [ ] T237 Test responsive design on actual devices (iPhone, iPad, Android, desktop browsers)
- [ ] T238 Code cleanup and refactoring (remove dead code, add comments, fix linting issues)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - start immediately
- **Foundational (Phase 2)**: Depends on Setup - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational - MVP foundation
- **User Story 2 (Phase 4)**: Depends on Foundational - can run parallel with US1 if staffed
- **User Story 5 (Phase 5)**: Depends on US1 and US2 - enhances existing functionality with responsive design
- **User Story 3 (Phase 6)**: Depends on US2 - needs tasks to analyze
- **User Story 4 (Phase 7)**: Depends on US3 - builds on Strategist priorities
- **User Story 6 (Phase 8)**: Depends on US2, US3, US4 - logs all AI actions
- **Polish (Phase 9)**: Depends on all desired user stories

### User Story Dependencies

```
Foundational (Phase 2) ← BLOCKS everything below
    ↓
    ├─→ US1: Auth (P1) ← MVP - no dependencies on other stories
    ├─→ US2: Tasks (P2) ← independent, can run parallel with US1
    └─→ US5: Responsive (P2) ← enhances US1 + US2 after they exist
           ↓
           US3: Strategist (P3) ← needs US2 tasks
              ↓
              US4: Timekeeper (P4) ← builds on US3 priorities
                 ↓
                 US6: Activity Stream (P5) ← logs US2, US3, US4 actions
```

### Within Each User Story (TDD Order)

1. **Tests FIRST** (T032-T041 for US1): Write contract, integration, E2E tests - ensure they FAIL
2. **Backend Models** (T042-T043): Database schema and migrations
3. **Backend Schemas** (T044): Request/response validation
4. **Backend Repositories** (T045): Data access layer
5. **Backend Routers** (T046-T048): API endpoints
6. **Frontend Pages** (T051-T052): Route structure
7. **Frontend Components** (T053-T060): UI components and forms
8. **Frontend Integration** (T054-T055): API calls and state management
9. **Unit Tests** (T061-T067): Test individual functions/components
10. **Verify all tests PASS** - green phase complete

### Parallel Opportunities

**Setup Phase (T001-T010)**: All tasks marked [P] can run in parallel (7 parallel tasks)

**Foundational Phase (T011-T031)**: Backend, Frontend, Testing foundations can run in parallel (3 workstreams)

**User Story Tests**: All test tasks within a story marked [P] can run in parallel
- US1: T032-T041 (10 tests in parallel)
- US2: T068-T079 (12 tests in parallel)
- US3: T131-T134 (4 tests in parallel)
- US4: T161-T164 (4 tests in parallel)
- US6: T190-T192 (3 tests in parallel)

**User Story Models**: Backend models marked [P] can run in parallel
- US2: T080, T081 (2 models in parallel)
- US3: T135 (1 model)
- US4: T165 (1 model)
- US6: T193 (1 model)

**Frontend Pages**: Pages marked [P] can run in parallel
- US1: T051, T052 (2 pages in parallel)
- US2: T094, T095 (2 pages in parallel)
- US5: All layout tasks (T120-T130) can be parallelized

**Polish Phase (T216-T238)**: Most polish tasks marked [P] can run in parallel (16 parallel tasks)

---

## Parallel Example: User Story 1 (Account Registration and Access)

### Launch all tests together (TDD - Red phase):
```bash
# Terminal 1: Contract tests
Task T032: "Contract test for POST /api/v1/auth/register"
Task T033: "Contract test for POST /api/v1/auth/login"
Task T034: "Contract test for POST /api/v1/auth/logout"
Task T035: "Contract test for POST /api/v1/auth/refresh"
Task T036: "Contract test for GET /api/v1/users/me"

# Terminal 2: Integration tests
Task T037: "Integration test for full registration flow"
Task T038: "Integration test for login/logout cycle"
Task T039: "Integration test for session persistence"

# Terminal 3: E2E tests
Task T040: "E2E test for registration flow"
Task T041: "E2E test for login flow"
```

### Launch frontend pages together (after backend API exists):
```bash
# Terminal 1:
Task T051: "Create registration page in frontend/app/(auth)/register/page.tsx"

# Terminal 2:
Task T052: "Create login page in frontend/app/(auth)/login/page.tsx"
```

---

## Implementation Strategy

### MVP First (Recommended)

**Goal**: Deliver working authentication system ASAP

1. ✅ Complete **Phase 1: Setup** (T001-T010)
2. ✅ Complete **Phase 2: Foundational** (T011-T031) - CRITICAL
3. ✅ Complete **Phase 3: User Story 1** (T032-T067) - Auth system
4. **STOP and VALIDATE**: Test registration, login, session persistence
5. Deploy/demo MVP - students can create accounts and access workspace

### Incremental Delivery (Full Feature Set)

1. **Setup + Foundation** → T001-T031 complete
2. **Add US1 (Auth)** → T032-T067 → Test independently → **Deploy MVP** 🎯
3. **Add US2 (Tasks)** → T068-T115 → Test independently → **Deploy v2** (core value!)
4. **Add US5 (Responsive)** → T116-T130 → Test independently → **Deploy v3** (mobile support!)
5. **Add US3 (Strategist)** → T131-T160 → Test independently → **Deploy v4** (AI insights!)
6. **Add US4 (Timekeeper)** → T161-T189 → Test independently → **Deploy v5** (scheduling!)
7. **Add US6 (Activity Stream)** → T190-T215 → Test independently → **Deploy v6** (full transparency!)
8. **Polish** → T216-T238 → Final production release

Each increment adds value without breaking previous functionality.

### Parallel Team Strategy

With 3 developers after Foundational phase completes:

**Week 1-2**:
- Developer A: US1 (Auth) - T032-T067
- Developer B: US2 (Tasks) - T068-T115
- Developer C: Setup testing infrastructure and help with blockers

**Week 3**:
- All: Integrate US1 + US2, test together, deploy MVP

**Week 4**:
- Developer A: US5 (Responsive) - T116-T130
- Developer B: US3 (Strategist) - T131-T160
- Developer C: US4 (Timekeeper) - T161-T189

**Week 5**:
- Developer A: US6 (Activity Stream) - T190-T215
- Developer B + C: Polish - T216-T238

---

## Coverage Summary

**Total Tasks**: 238 tasks

**Breakdown by Phase**:
- Phase 1 (Setup): 10 tasks
- Phase 2 (Foundational): 21 tasks
- Phase 3 (US1 - Auth): 36 tasks (10 contract/integration/E2E + 19 implementation + 7 unit tests)
- Phase 4 (US2 - Tasks): 48 tasks (12 contract/integration/E2E + 29 implementation + 7 unit tests)
- Phase 5 (US5 - Responsive): 15 tasks (4 E2E + 11 implementation)
- Phase 6 (US3 - Strategist): 30 tasks (4 integration + 22 implementation + 4 unit tests)
- Phase 7 (US4 - Timekeeper): 29 tasks (4 integration + 21 implementation + 4 unit tests)
- Phase 8 (US6 - Activity Stream): 26 tasks (3 integration + 20 implementation + 3 unit tests)
- Phase 9 (Polish): 23 tasks

**Test Coverage**: 80+ test tasks (contract, integration, E2E, unit) - exceeds 80% coverage target

**Parallelization Opportunities**: 100+ tasks marked [P] for parallel execution

**MVP Scope** (Phases 1-3): 67 tasks to working authentication system

**Full Feature Set** (All phases): 238 tasks to complete platform

---

## Notes

- **[P]** = Parallelizable (different files, no dependencies)
- **[Story]** label maps to user stories from spec.md for traceability
- Each user story independently completable and testable
- **TDD enforced**: Tests written first, must FAIL before implementation (Red-Green-Refactor)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Performance targets: <200ms API p95, <2s Strategist, <10s Timekeeper
- Security: JWT HTTP-only cookies, bcrypt hashing, user_id isolation
- All queries MUST filter by user_id for data isolation

---

**Task Generation Complete** ✅

**Ready for Implementation**: Run `/sp.implement` to begin execution following TDD cycle
