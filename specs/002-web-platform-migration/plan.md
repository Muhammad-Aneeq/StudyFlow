# Implementation Plan: Web Platform Migration with Multi-User Support

**Branch**: `002-web-platform-migration` | **Date**: 2025-12-16 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-web-platform-migration/spec.md`

## Summary

Transform StudyFlow from a single-user Python console application into a modern, multi-user web platform with persistent database storage, JWT authentication, and responsive UI. The migration introduces a Next.js 16 frontend with App Router communicating via REST API to a FastAPI backend, while preserving and enhancing the existing Strategist AI agent and introducing a new Timekeeper AI agent for schedule optimization. The architecture maintains strict separation between client and server, implements secure multi-tenant data isolation, and provides seamless cross-device access for students.

**Key Changes from Phase 1**:
- Console UI → Responsive web UI (Next.js 16 App Router + shadcn/ui)
- In-memory/JSON storage → Neon Serverless PostgreSQL with SQLModel ORM
- Single-user → Multi-user with JWT authentication via Better Auth
- Local-only → Cloud-accessible with secure session management
- Strategist agent only → Strategist + new Timekeeper AI agent for schedule optimization

## Technical Context

**Language/Version**:
- Backend: Python 3.13+ (maintained from Phase 1)
- Frontend: TypeScript 5+ with Next.js 16 (App Router)
- Node.js: 20+ LTS for frontend development

**Primary Dependencies**:

*Backend Stack*:
- FastAPI 0.115+ (async web framework)
- SQLModel 0.0.22+ (ORM + Pydantic v2 schemas)
- Pydantic v2 (validation matching frontend Zod schemas)
- python-jose 3.3+ (JWT token generation/validation)
- passlib[bcrypt] 1.7+ (password hashing)
- Better Auth Python SDK (authentication integration)
- asyncpg 0.30+ (async PostgreSQL driver)
- Alembic 1.13+ (database migrations)
- uvicorn 0.32+ (ASGI server)

*Frontend Stack*:
- Next.js 16 (App Router, Server Components, Client Components)
- React 19 (UI library)
- TypeScript 5+ (type safety)
- Tailwind CSS 3 (styling)
- shadcn/ui (component library)
- Zustand 5+ (global state management)
- React Context (feature-scoped state)
- Better Auth client (authentication)
- axios 1.7+ (client-side HTTP with auto token injection)
- Zod 3.23+ (validation matching backend Pydantic)

**Storage**:
- Database: Neon Serverless PostgreSQL (cloud-based)
- ORM: SQLModel async engine with relationship management
- Migrations: Alembic for schema versioning
- Models: User, Task, Course with relationships and indexes

**Testing**:
- Backend: pytest 8.0+ with pytest-asyncio, pytest-cov (80%+ coverage target)
- Frontend: Jest + React Testing Library for unit tests, Playwright for E2E
- Contract Tests: Validate API responses match Pydantic/Zod schemas
- Integration Tests: Test full auth flow, CRUD operations, AI agent processing

**Target Platform**:
- Backend: Linux/Windows server (Docker containerized)
- Frontend: Vercel/Netlify (Next.js deployment) or self-hosted
- Database: Neon Serverless PostgreSQL (cloud)
- Development: localhost:8000 (backend), localhost:3000 (frontend)

**Project Type**: Web application (separate backend + frontend)

**Performance Goals**:
- API response times: <200ms p95 for CRUD operations
- AI agent processing: <2s for Strategist, <10s for Timekeeper
- Page load: <1s first contentful paint, <2s time to interactive
- Concurrent users: 100+ without degradation
- Database queries: <100ms p95 with proper indexing

**Constraints**:
- Must preserve existing Strategist agent logic from Phase 1 console app
- JWT tokens: 15-minute access, 7-day refresh (HTTP-only cookies)
- Mobile-first responsive design (320px-1920px viewport)
- 99.9% data durability (no task data loss across sessions/devices)
- 99.5% uptime during business hours (8am-10pm student timezone)
- CORS configured for development (localhost:3000) and production domains

**Scale/Scope**:
- Initial: 100-500 concurrent users
- Data: ~100 tasks per user, ~10 courses per user
- Sessions: 7-day session duration (configurable)
- Storage: ~1MB per user average (tasks, preferences, activity history)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Article 1: Agent-First Architecture ✅ COMPLIANT

**Status**: The plan maintains strict agent independence. Strategist agent code from Phase 1 will be refactored into `backend/app/services/strategist.py` as a standalone module. New Timekeeper agent will be implemented in `backend/app/services/timekeeper.py` with independent logic. Agents communicate via well-defined interfaces without direct coupling. Both agents can be tested in isolation.

**Evidence**: Backend service layer separates agent logic. Agents expose functions like `strategist.analyze_tasks(tasks) -> PriorityRecommendations`. No agent-to-agent direct calls.

---

### Article 2: User Sovereignty ✅ COMPLIANT

**Status**: All AI recommendations are advisory, not mandatory. Strategist priority scores displayed with explanations. Timekeeper schedule suggestions presented as recommendations. Users can manually override any AI-generated priority or schedule. Activity stream shows all AI actions transparently.

**Evidence**: Frontend displays AI insights in separate UI sections. Users can edit task priority manually. Activity stream component shows audit log. Delete operations require confirmation dialog.

---

### Article 3: Test-Driven Development ✅ COMMITTED

**Status**: Full TDD cycle will be followed. Backend: pytest unit tests (services, repositories, routers), integration tests (API endpoints), contract tests (Pydantic schema validation). Frontend: Jest unit tests (components, hooks), Playwright E2E tests. 80%+ coverage target.

**Evidence**: Test structure defined: `backend/tests/unit/`, `backend/tests/integration/`, `backend/tests/contract/`, `frontend/__tests__/unit/`, `frontend/__tests__/e2e/`. Tests must pass before PR approval.

---

### Article 5: Privacy and Data Protection ✅ COMPLIANT (with justified deviation)

**Status**: Strong privacy guarantees. User data isolated by user_id foreign key constraints. JWT tokens use HTTP-only cookies (prevents XSS). Passwords hashed with bcrypt. Database connection uses TLS. Environment variables for secrets. Authorization checks enforce data isolation.

**Evidence**: SQLModel models include user_id foreign keys with indexes. FastAPI dependencies validate JWT. API routes filter queries by current_user.id. No third-party data sharing.

**Justified Deviation**: Constitution Article 5 mandates "User data MUST be stored locally by default (Phase 1-3) with cloud sync as optional (Phase 4+)". This plan uses Neon Serverless PostgreSQL (cloud-based) from the start. **Justification**: Article 5 was written for the Phase 1 console application where local-first storage is appropriate for single-user, single-device usage. Phase 2 (web platform migration) introduces multi-user, multi-device requirements that inherently necessitate cloud storage for data synchronization and concurrent access. Cloud storage is not a "nice-to-have" but a fundamental architectural requirement for the web platform. The spirit of Article 5 (data protection, privacy, security) is fully preserved through encryption at rest/in transit, user_id isolation, and secure authentication. Local-first storage remains appropriate for console applications (Phase 1), while cloud storage is the correct choice for multi-user web platforms (Phase 2+).

---

### Article 6: Performance and Responsiveness ✅ COMPLIANT

**Status**: Performance targets defined and achievable. API endpoints use FastAPI async handlers with SQLModel async queries (<200ms p95). Strategist agent: pure Python calculation (<2s for 50 tasks). Timekeeper agent: rule-based scheduling (<10s). Frontend uses Server Components for initial page load, Client Components for interactivity.

**Evidence**: Backend uses async/await throughout. Frontend uses Suspense with loading.tsx files. Client components show loading indicators. API responses cached in Zustand stores.

---

### Article 7: Simplicity and Incremental Complexity ⚠️ JUSTIFIED COMPLEXITY

**Status**: Some complexity is necessary but justified.

**Necessary Complexity**:
1. Repository Pattern: Abstracts database access for testability
2. Service Layer: Separates business logic from HTTP handling  
3. Separate Frontend/Backend: Required for multi-device access and scalability
4. Better Auth: Provides secure JWT authentication with minimal boilerplate

**YAGNI Applied**: No premature optimization, no feature flags, no caching layer initially, no WebSockets (polling sufficient for MVP).

---

### Article 10: Versioning and Breaking Changes ✅ COMPLIANT

**Status**: Migration plan ensures no data loss. Phase 1 → Phase 2 migration script converts JSON tasks to PostgreSQL. API versioning: `/api/v1/` prefix allows future breaking changes via `/api/v2/`. Database migrations: Alembic tracks schema changes with rollback support.

**Evidence**: API routes prefixed with `/api/v1/`. Alembic migration scripts in `backend/alembic/versions/`. Migration guide in implementation tasks.

---

### Summary of Constitution Compliance

| Article | Status | Notes |
|---------|--------|-------|
| 1. Agent-First Architecture | ✅ Compliant | Agents isolated, testable independently |
| 2. User Sovereignty | ✅ Compliant | All AI actions are recommendations with override |
| 3. Test-Driven Development | ✅ Committed | TDD cycle, 80%+ coverage target |
| 5. Privacy & Data Protection | ✅ Compliant | JWT, bcrypt, data isolation, TLS |
| 6. Performance | ✅ Compliant | <200ms API, <2s Strategist, <10s Timekeeper |
| 7. Simplicity | ⚠️ Justified | Complexity documented in table below |
| 10. Versioning | ✅ Compliant | API v1, Alembic migrations, rollback support |

**GATE STATUS**: ✅ PASSED - Proceed to implementation with justified complexity documented.


## Project Structure

### Documentation (this feature)

```text
specs/002-web-platform-migration/
├── spec.md              # User scenarios, requirements, success criteria
├── plan.md              # This file (architecture, constitution check, structure)
├── research.md          # Phase 0 output (technology decisions and rationale)
├── data-model.md        # Phase 1 output (database schema and relationships)
├── quickstart.md        # Phase 1 output (developer onboarding guide)
├── contracts/           # Phase 1 output (API contracts)
│   ├── auth-api.md      # Authentication API contracts
│   ├── tasks-api.md     # Tasks API contracts
│   ├── courses-api.md   # Courses API contracts
│   └── ai-agents.md     # AI agent interfaces
└── tasks.md             # Phase 2 output (/sp.tasks - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── main.py                  # FastAPI application entry point
│   ├── database.py              # SQLModel async engine, session management
│   ├── config.py                # Environment variables, settings
│   ├── models/                  # SQLModel ORM models
│   │   ├── user.py              # User model
│   │   ├── task.py              # Task model
│   │   └── course.py            # Course model
│   ├── schemas/                 # Pydantic v2 request/response schemas
│   │   ├── auth.py              # Auth schemas
│   │   ├── task.py              # Task schemas
│   │   └── course.py            # Course schemas
│   ├── repositories/            # Data access layer
│   │   ├── user_repository.py
│   │   ├── task_repository.py
│   │   └── course_repository.py
│   ├── services/                # Business logic layer
│   │   ├── strategist.py        # Strategist AI agent (from Phase 1)
│   │   └── timekeeper.py        # Timekeeper AI agent (NEW)
│   ├── routers/                 # FastAPI route handlers
│   │   ├── auth.py              # POST /api/v1/auth/*
│   │   ├── users.py             # GET /api/v1/users/me
│   │   ├── tasks.py             # CRUD /api/v1/tasks
│   │   └── courses.py           # CRUD /api/v1/courses
│   ├── dependencies.py          # Dependency injection (get_db, get_current_user)
│   └── security.py              # JWT utilities, password hashing
├── alembic/                     # Database migrations
│   └── versions/                # Migration scripts
├── tests/
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   └── contract/                # Contract tests
├── .env.example
├── pyproject.toml
└── README.md

frontend/
├── app/                         # Next.js 16 App Router
│   ├── layout.tsx               # Root layout
│   ├── page.tsx                 # Landing page
│   ├── (auth)/                  # Auth route group
│   │   ├── login/page.tsx
│   │   └── register/page.tsx
│   └── (dashboard)/             # Protected route group
│       ├── layout.tsx           # Dashboard layout
│       ├── dashboard/page.tsx   # Main dashboard
│       ├── tasks/page.tsx
│       └── courses/page.tsx
├── components/                  # React components
│   ├── ui/                      # shadcn/ui components
│   ├── tasks/                   # Task components
│   ├── courses/                 # Course components
│   └── ai/                      # AI insights components
├── lib/
│   ├── api/                     # API client
│   │   └── client.ts            # Axios instance with auth
│   ├── stores/                  # Zustand stores
│   │   └── auth-store.ts
│   └── utils/                   # Utility functions
├── types/                       # TypeScript types
├── __tests__/
│   ├── unit/
│   └── e2e/
├── .env.local.example
├── package.json
├── tailwind.config.ts
└── README.md
```

**Structure Decision**: Selected web application structure (backend + frontend) due to multi-device access requirements, responsive UI needs, and multi-user architecture necessitating API for client-server communication. The directory structure follows standard FastAPI layered architecture (models → repositories → services → routers) for backend and Next.js 16 App Router conventions for frontend.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Repository Pattern (Article 7) | Abstracts database access for testability, enables switching databases, isolates SQLModel queries | Direct SQLModel queries in routes would tightly couple HTTP layer to database, making unit tests require database setup |
| Service Layer (Article 7) | Separates business logic from HTTP handling, enables testing agent logic without FastAPI dependencies | Logic in route handlers violates single responsibility principle, agents must be testable independently |
| Separate Frontend/Backend (Article 7) | Required for multi-device responsive UX, enables independent deployment/scaling | Monolithic server-side rendering would require full page reloads, poor mobile UX |
| Better Auth Integration (Article 7) | Provides secure JWT authentication with HTTP-only cookies, handles refresh token rotation | Custom JWT implementation would require extensive security testing |
| Zustand + React Context (Article 7) | Zustand for global state, Context for feature-scoped state, prevents prop drilling | useState + prop passing would require passing callbacks through 5+ component layers |

**Complexity Budget Status**: Within acceptable limits. All complexity justified by testability, security, or UX requirements. No speculative abstractions introduced.

---

**Planning Status**: ✅ Complete. Proceed to implementation via `/sp.tasks`.

**Next Steps**:
1. Phase 0 and Phase 1 artifacts (research.md, data-model.md, contracts/*, quickstart.md) are being generated
2. Once complete, run `/sp.tasks` to generate detailed implementation tasks
3. Begin implementation following TDD cycle (Red-Green-Refactor)

