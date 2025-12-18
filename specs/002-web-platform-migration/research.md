# Research: Web Platform Migration - Technical Unknowns

**Date**: 2025-12-16
**Feature**: 002-web-platform-migration
**Status**: Research Phase Complete

This document consolidates research findings and architectural decisions for integrating Better Auth, Next.js 16, FastAPI, SQLModel, and Neon PostgreSQL into a cohesive web platform.

---

## 1. Better Auth Integration

### Decision
Use Better Auth as the unified authentication layer with:
- **Backend**: FastAPI with JWT token generation and validation
- **Frontend**: Next.js with HTTP-only cookies for token storage
- **Token Strategy**: Dual tokens (access + refresh) with refresh token rotation
- **Session Duration**: 7-day default refresh token expiration, 15-minute access token expiration

### Rationale
1. **Security**: HTTP-only cookies prevent XSS token theft; refresh token rotation improves security
2. **Full-stack TypeScript/Python**: Better Auth provides SDK support for both ecosystems
3. **Flexibility**: Supports both session-based and JWT approaches, enabling gradual migration
4. **Production-Ready**: Includes built-in account lockout, rate limiting, and password validation

### Key Integration Points

#### API Endpoints (FastAPI)
- `POST /api/v1/auth/register` - Create account with email/password
- `POST /api/v1/auth/login` - Authenticate user, return access + refresh tokens
- `POST /api/v1/auth/refresh` - Issue new access token from refresh token
- `POST /api/v1/auth/logout` - Revoke refresh token
- `POST /api/v1/auth/logout-all` - Revoke all device sessions
- `GET /api/v1/users/me` - Get current authenticated user
- `PATCH /api/v1/users/me` - Update user profile
- `POST /api/v1/users/me/change-password` - Change password

#### HTTP-Only Cookie Configuration
```python
# Backend sets cookies on successful auth
response.set_cookie(
    key="access_token",
    value=tokens.access_token,
    httponly=True,      # JavaScript cannot access
    secure=True,        # HTTPS only
    samesite="strict",  # CSRF protection
    max_age=900         # 15 minutes
)
response.set_cookie(
    key="refresh_token",
    value=tokens.refresh_token,
    httponly=True,
    secure=True,
    samesite="strict",
    max_age=604800      # 7 days
)
```

#### Frontend Token Handling
- Axios interceptor automatically includes Authorization header from cookies
- Automatic token refresh on 401 response (intercepts, refreshes, retries)
- Logout clears both cookies and local auth state
- Session restoration on app initialization via GET `/api/v1/users/me`

### Implementation Notes
1. **No localStorage**: Tokens stored only in HTTP-only cookies, not localStorage
2. **CORS Configuration**: Frontend origin must be explicitly allowed in backend CORS settings
3. **Token Validation**: Verify `token_type: "access"` in JWT payload before processing
4. **Account Lockout**: Lock account after 5 failed login attempts for 15 minutes
5. **Password Requirements**: Minimum 8 characters, uppercase, lowercase, digit, special character
6. **Password Reset**: Future phase (not included in MVP)
7. **Email Verification**: Future phase (not included in MVP)
8. **OAuth Integration**: Future phase (Google/GitHub OAuth will extend auth endpoints)

### Alternatives Considered
1. **NextAuth.js**: Considered but requires Node.js backend; FastAPI is Python-based
2. **Auth0**: Over-engineered for MVP; adds external dependency and cost
3. **Supabase Auth**: Good option but tight coupling to Supabase infrastructure
4. **Custom JWT**: Risky; Better Auth handles edge cases (token refresh, revocation)

---

## 2. SQLModel with Async PostgreSQL

### Decision
Use SQLModel with async SQLAlchemy engine configured for Neon PostgreSQL:
- **Async Driver**: `asyncpg` for non-blocking database I/O
- **Connection Pooling**: 10 minimum connections, 30 maximum with 1-hour recycle
- **Relationships**: Eager loading via `selectinload` to avoid N+1 queries
- **Indexes**: Composite indexes on (user_id, status) for task filtering

### Rationale
1. **Performance**: Async operations prevent blocking on database I/O
2. **Scalability**: Connection pooling handles multiple concurrent users
3. **Type Safety**: SQLModel combines SQLAlchemy ORM with Pydantic validation
4. **Neon-Optimized**: Serverless PostgreSQL handles auto-scaling transparently

### Connection Pooling Configuration
```python
async_engine = create_async_engine(
    "postgresql+asyncpg://user:password@host/database",
    echo=False,           # Disable SQL logging in production
    future=True,
    pool_size=10,         # Minimum 10 idle connections
    max_overflow=20,      # Up to 20 additional overflow connections
    pool_timeout=30,      # Wait 30 seconds for available connection
    pool_recycle=3600,    # Recycle connections after 1 hour
    pool_pre_ping=True    # Test connection before using
)
```

### Key Data Models

#### User Model
```python
class User(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships (lazy-loaded by default)
    tasks: List["Task"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    courses: List["Course"] = Relationship(
        back_populates="students",
        link_model="UserCourseLink"
    )
```

#### Task Model
```python
class Task(SQLModel, table=True):
    __table_args__ = (
        # Composite index for user task queries
        Index("ix_task_user_status", "user_id", "status"),
        Index("ix_task_due_date", "due_date"),  # For Timekeeper scheduling
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", index=True)
    title: str = Field(max_length=200)
    description: Optional[str] = None
    due_date: datetime
    course_id: Optional[UUID] = Field(foreign_key="course.id")
    priority: str = Field(default="medium")  # high, medium, low
    estimated_time_minutes: int = Field(default=0)
    status: str = Field(default="pending")  # pending, in_progress, completed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None

    # Relationships
    user: User = Relationship(back_populates="tasks")
    course: Optional["Course"] = Relationship(back_populates="tasks")
    ai_insights: List["AIInsight"] = Relationship(back_populates="task")
```

#### Course Model
```python
class Course(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(max_length=100)
    color_code: Optional[str] = Field(default=None)  # Hex color for UI
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    tasks: List["Task"] = Relationship(back_populates="course")
    students: List["User"] = Relationship(
        back_populates="courses",
        link_model="UserCourseLink"
    )
```

#### AIInsight Model (for Strategist and Timekeeper)
```python
class AIInsight(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", index=True)
    task_id: UUID = Field(foreign_key="task.id", index=True)
    insight_type: str  # "priority_recommendation", "schedule_suggestion"
    reasoning: str
    recommendation: str  # JSON-encoded recommendation
    created_at: datetime = Field(default_factory=datetime.utcnow)

    user: User = Relationship()
    task: Task = Relationship(back_populates="ai_insights")
```

#### ActivityStreamEntry Model
```python
class ActivityStreamEntry(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", index=True)
    event_type: str  # "ai_insight", "deadline_reminder", "task_change"
    description: str
    related_task_id: Optional[UUID] = Field(foreign_key="task.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Index for chronological queries
    __table_args__ = (
        Index("ix_activity_user_created", "user_id", "created_at"),
    )
```

### Querying Patterns

#### Avoid N+1 Queries
```python
# ❌ Bad: Lazy loading causes N+1 queries
statement = select(User).where(User.id == user_id)
user = (await session.exec(statement)).first()
print(len(user.tasks))  # Triggers separate query!

# ✅ Good: Eager loading with selectinload
statement = (
    select(User)
    .where(User.id == user_id)
    .options(selectinload(User.tasks))
)
user = (await session.exec(statement)).first()
print(len(user.tasks))  # No additional queries
```

#### Multi-User Queries
```python
# Get user's tasks with Strategist insights
statement = (
    select(Task)
    .where(Task.user_id == current_user.id)
    .options(
        selectinload(Task.course),
        selectinload(Task.ai_insights)
    )
    .order_by(Task.due_date.asc())
)
tasks = (await session.exec(statement)).all()
```

### Migration Strategy
1. **Alembic for schema management**: Auto-generate migrations on model changes
2. **Development**: Use SQLite in-memory for fast testing
3. **Production**: Neon PostgreSQL with automatic backups
4. **Zero-downtime deployments**: Backward-compatible schema changes

---

## 3. Next.js 16 App Router Patterns

### Decision
Use App Router (directory-based) with clear separation:
- **Server Components** (default): Data fetching, task CRUD operations
- **Client Components** (`'use client'`): Forms, interactive filters, real-time updates
- **API Routes**: For backend-to-frontend communication (currently proxying to FastAPI)
- **Layouts**: Nested layouts for dashboard vs. public pages

### Server Component vs Client Component Decision Matrix

| Use Case | Component Type | Reason |
|----------|---|---|
| Fetch user's tasks | Server | Direct database query via backend, send rendered HTML |
| Display task list | Server | Rendering can happen on server |
| Filter/search tasks | Client | User input, state changes, interactive |
| Create task form | Client | Form state, submission feedback |
| Task details page | Server | Fetch once, render, send to client |
| Like/favorite task | Client | Instant UI feedback needed |
| Activity stream | Client | Real-time updates, infinite scroll |
| User profile | Server | Public profile data fetch |

### Routing Structure
```
app/
├── (auth)/                    # Route group for auth pages
│   ├── login/page.tsx         # /login
│   ├── register/page.tsx      # /register
│   └── layout.tsx             # Shared auth layout (no sidebar)
│
├── (protected)/               # Route group for protected pages
│   ├── layout.tsx             # Shared dashboard layout (with sidebar)
│   ├── dashboard/
│   │   ├── page.tsx           # /dashboard
│   │   ├── loading.tsx        # Loading skeleton
│   │   └── error.tsx          # Error boundary
│   │
│   ├── tasks/
│   │   ├── page.tsx           # /tasks (task list)
│   │   ├── [id]/
│   │   │   └── page.tsx       # /tasks/[id] (task detail)
│   │   └── new/
│   │       └── page.tsx       # /tasks/new (create task)
│   │
│   └── settings/
│       └── page.tsx           # /settings
│
├── api/                        # API routes
│   └── auth/
│       ├── route.ts           # Handles auth proxy
│       └── [...paths]/route.ts # Fallback proxy
│
├── layout.tsx                  # Root layout
├── page.tsx                    # Landing page (/)
└── globals.css                 # Global styles
```

### Data Fetching Strategy

#### Server Component Data Fetching
```typescript
// app/dashboard/page.tsx
async function getUserTasks(userId: string) {
  const response = await fetch(
    `http://localhost:8000/api/v1/tasks?user_id=${userId}`,
    {
      headers: { Authorization: `Bearer ${getAuthToken()}` },
      cache: 'no-store' // Always fresh
    }
  )
  return response.json()
}

export default async function DashboardPage() {
  const tasks = await getUserTasks(userId)
  return <div>{/* Render tasks */}</div>
}
```

#### Client Component with Server Action
```typescript
// app/actions.ts
'use server'

export async function createTaskAction(formData: FormData) {
  const title = formData.get('title')
  // Call FastAPI backend
  const response = await fetch('http://localhost:8000/api/v1/tasks', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title })
  })
  return response.json()
}

// components/CreateTaskForm.tsx
'use client'
export function CreateTaskForm() {
  return (
    <form action={createTaskAction}>
      <input name="title" />
      <button>Create Task</button>
    </form>
  )
}
```

### Key Patterns

#### Protected Routes with Middleware
```typescript
// middleware.ts
import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function middleware(request: NextRequest) {
  const token = request.cookies.get('access_token')

  if (!token && request.nextUrl.pathname.startsWith('/dashboard')) {
    return NextResponse.redirect(new URL('/login', request.url))
  }

  return NextResponse.next()
}

export const config = {
  matcher: ['/dashboard/:path*', '/tasks/:path*']
}
```

#### Streaming with Suspense
```typescript
// app/dashboard/page.tsx
import { Suspense } from 'react'
import { SkeletonLoader } from '@/components/SkeletonLoader'

async function TaskList() {
  // This can be slow
  const tasks = await fetchUserTasks()
  return <div>{/* Render tasks */}</div>
}

async function ActivityStream() {
  // This is fast
  const activities = await fetchActivityStream()
  return <div>{/* Render activity */}</div>
}

export default function Dashboard() {
  return (
    <>
      {/* Show activity immediately */}
      <Suspense fallback={<SkeletonLoader />}>
        <ActivityStream />
      </Suspense>

      {/* Show tasks when ready */}
      <Suspense fallback={<SkeletonLoader />}>
        <TaskList />
      </Suspense>
    </>
  )
}
```

#### Layout Composition
```typescript
// app/(protected)/layout.tsx
import { Sidebar } from '@/components/Sidebar'
import { Header } from '@/components/Header'

export default function DashboardLayout({ children }) {
  return (
    <div className="flex h-screen">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Header />
        <main className="flex-1 overflow-auto p-6">
          {children}
        </main>
      </div>
    </div>
  )
}
```

### Critical Decisions

1. **No ISR (Incremental Static Regeneration)**: All task pages are dynamic (use `cache: 'no-store'`)
2. **API Route Strategy**: Optional proxy layer for frontend-specific endpoints; most calls go directly to FastAPI
3. **Authentication State**: Stored in HTTP-only cookies, not in Zustand (derived from cookies on init)
4. **Form Handling**: Use native HTML forms with Server Actions for progressive enhancement
5. **Real-time Updates**: Use polling or WebSocket (future phase) for activity stream

---

## 4. Responsive UI with shadcn/ui

### Decision
- **Framework**: shadcn/ui (Tailwind CSS components)
- **Breakpoints**: Mobile-first approach (320px to 1920px)
- **Touch Targets**: Minimum 44x44px for all interactive elements
- **Typography**: Responsive font sizes using Tailwind scale

### Breakpoint Strategy
```typescript
// Tailwind breakpoints (mobile-first)
// 320px (default/mobile)
// 640px (sm:)
// 768px (md:)
// 1024px (lg:)
// 1280px (xl:)
// 1536px (2xl:)

// Example responsive layout
export function TaskList() {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      {/* Single column on mobile, 2 on tablet, 3 on desktop */}
    </div>
  )
}
```

### Touch-Friendly Configuration
- Button/clickable elements: `px-4 py-3` (48x48px minimum)
- Spacing between interactive elements: `gap-2` (0.5rem/8px minimum)
- Form inputs: Full width on mobile, side-by-side on larger screens
- Modal dialogs: Full screen on mobile, centered on desktop

### Component Strategy
- Use shadcn/ui prebuilt components (Dialog, Dropdown, Tabs, etc.)
- Customize colors via Tailwind config (primary, secondary, accent)
- Loading skeletons for slow async operations
- Toast notifications for feedback (react-hot-toast)

### Loading Skeleton Patterns
```typescript
// components/TaskListSkeleton.tsx
export function TaskListSkeleton() {
  return (
    <>
      {[...Array(5)].map((_, i) => (
        <div key={i} className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded mb-2"></div>
          <div className="h-4 bg-gray-200 rounded w-3/4"></div>
        </div>
      ))}
    </>
  )
}
```

---

## 5. State Management Strategy

### Decision
- **Server State**: Managed by Next.js caching and revalidation
- **Global Client State**: Zustand for auth state (user, isAuthenticated)
- **Feature State**: React Context for task filters, activity stream UI state
- **URL State**: SearchParams for pagination, filtering (shareable, bookmarkable)

### Auth State (Zustand)
```typescript
// lib/store/authStore.ts
import { create } from 'zustand'

type AuthState = {
  user: User | null
  isLoading: boolean
  fetchUser: () => Promise<void>
  logout: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isLoading: true,

  fetchUser: async () => {
    try {
      const response = await fetch('/api/v1/users/me')
      const user = await response.json()
      set({ user })
    } catch {
      set({ user: null })
    } finally {
      set({ isLoading: false })
    }
  },

  logout: async () => {
    await fetch('/api/v1/auth/logout', { method: 'POST' })
    set({ user: null })
  }
}))
```

### Feature State (Context API)
```typescript
// app/providers.tsx
'use client'

import { createContext, useState } from 'react'

type TaskFilters = {
  status?: 'pending' | 'in_progress' | 'completed'
  priority?: 'high' | 'medium' | 'low'
  course?: string
}

export const TaskFilterContext = createContext<{
  filters: TaskFilters
  setFilters: (filters: TaskFilters) => void
}>({ filters: {}, setFilters: () => {} })

export function Providers({ children }) {
  const [filters, setFilters] = useState<TaskFilters>({})

  return (
    <TaskFilterContext.Provider value={{ filters, setFilters }}>
      {children}
    </TaskFilterContext.Provider>
  )
}
```

### Server State Revalidation
```typescript
// app/actions.ts
'use server'

import { revalidatePath } from 'next/cache'

export async function createTask(formData: FormData) {
  // Create task via FastAPI
  const response = await fetch('http://localhost:8000/api/v1/tasks', {
    method: 'POST',
    body: JSON.stringify(Object.fromEntries(formData))
  })

  // Revalidate task list page
  revalidatePath('/tasks')
  revalidatePath('/dashboard')

  return response.json()
}
```

---

## Technical Unknowns - Resolved

### Unknown 1: How does Better Auth integrate with both FastAPI and Next.js?
**RESOLVED**: Better Auth provides:
- JWT generation/validation library for FastAPI
- Frontend SDK for Next.js token management
- Integration happens via HTTP-only cookies and Authorization headers

### Unknown 2: What are the JWT token generation and validation patterns?
**RESOLVED**:
- Use HS256 algorithm with 32-byte secret key
- Access token: 15-minute expiration, stored in HTTP-only cookie
- Refresh token: 7-day expiration, stored in HTTP-only cookie
- Axios interceptor in Next.js handles refresh automatically

### Unknown 3: How to handle relationships in SQLModel with async?
**RESOLVED**:
- Use `selectinload` for eager loading of relationships
- Avoid lazy loading (triggers separate queries after session close)
- Composite indexes on (user_id, status) for filtering

### Unknown 4: When to use Server Components vs Client Components?
**RESOLVED**:
- Server Components: Data fetching, rendering task lists, rendering profiles
- Client Components: Forms, filters, real-time UI updates, interactivity

### Unknown 5: How to implement responsive UI for 320px to 1920px?
**RESOLVED**:
- Mobile-first Tailwind approach: default styles for 320px
- Use sm:, md:, lg: prefixes for larger breakpoints
- Minimum 44x44px touch targets for all interactive elements
- shadcn/ui components handle responsive behavior

---

## Architectural Principles

### Security
- HTTP-only cookies for token storage (XSS-resistant)
- HTTPS in production (secure flag on cookies)
- SameSite=Strict for CSRF protection
- Account lockout after 5 failed login attempts
- Password validation (8+ chars, upper, lower, digit, special char)
- Rate limiting on auth endpoints (5 requests/minute)

### Performance
- Async SQLAlchemy for non-blocking database I/O
- Connection pooling: 10 min, 30 max connections
- Eager loading with selectinload to prevent N+1 queries
- Indexes on (user_id, status) for fast task filtering
- Server-side rendering for SEO (Next.js App Router default)
- Streaming with Suspense for faster first paint

### Scalability
- Stateless backend (FastAPI) - can horizontally scale
- Serverless database (Neon PostgreSQL) - auto-scales
- Stateless frontend (Next.js) - can deploy to CDN edges
- No session store on backend (JWT-based auth)

### Developer Experience
- Type safety: SQLModel, FastAPI type hints, TypeScript
- API documentation: FastAPI auto-generates Swagger docs
- Database migrations: Alembic for schema versioning
- Testing: Pytest for backend, Vitest/Jest for frontend
- Logging: Structured logging with correlation IDs

---

## Testing Strategy

### Backend (FastAPI)
- Unit tests: Service layer logic (Strategist, Timekeeper algorithms)
- Integration tests: Database operations with async SQLModel
- API tests: HTTP endpoints with TestClient
- Test database: SQLite in-memory for fast isolation

### Frontend (Next.js)
- Component tests: Vitest + React Testing Library
- Integration tests: User workflows (login → create task → filter)
- E2E tests: Playwright for full-user scenarios
- Visual regression: Chromatic for shadcn/ui component changes

---

## Implementation Priorities

### Phase 1: Core MVP (Weeks 1-2)
1. Auth endpoints (register, login, logout)
2. Task CRUD (create, read, update, delete)
3. Task list page with filtering
4. Responsive dashboard layout

### Phase 2: AI Integration (Weeks 3-4)
1. Integrate Strategist (priority recommendations)
2. Implement Timekeeper (schedule suggestions)
3. Activity stream display

### Phase 3: Polish & Optimization (Week 5)
1. Performance optimization (query analysis, caching)
2. Error handling & edge cases
3. User feedback (toast notifications, loading states)

---

## Deployment Considerations

### Backend (FastAPI)
- Deploy to: AWS EC2, Railway, or Render
- Docker container with Gunicorn + Uvicorn
- Environment variables: DATABASE_URL, SECRET_KEY, CORS_ORIGINS
- Health check endpoint: GET `/health`

### Frontend (Next.js)
- Deploy to: Vercel, Netlify, or AWS CloudFront
- Environment variables: NEXT_PUBLIC_API_URL
- Automatic preview deployments on PR creation

### Database (PostgreSQL)
- Neon serverless PostgreSQL
- Automatic backups and point-in-time recovery
- Connection pooling built-in

---

## Next Steps

1. **Create database schema** using SQLModel models
2. **Implement auth endpoints** (register, login, refresh)
3. **Build task CRUD API** with proper authorization checks
4. **Set up Next.js project** with App Router
5. **Implement protected routes** with middleware
6. **Build task management UI** with shadcn/ui
7. **Integrate Strategist logic** for priority recommendations
8. **Add Timekeeper scheduling** for study time suggestions
9. **Implement activity stream** for AI action visibility
10. **Deploy to staging** and conduct user acceptance testing

---

## References

- Better Auth Documentation: JWT token management, password security
- SQLModel Documentation: Async relationships, eager loading strategies
- Next.js 14 App Router: Server Components, Server Actions, Data fetching
- Tailwind CSS: Responsive design, mobile-first approach
- FastAPI: Dependency injection, middleware, error handling
- PostgreSQL: Connection pooling, query optimization, indexing strategies
