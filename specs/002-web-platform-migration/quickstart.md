# QuickStart Guide: StudyFlow Web Platform

**Feature**: 002-web-platform-migration | **Date**: 2025-12-16

## Overview

StudyFlow Web Platform is a modern, multi-user web application that allows students to manage their academic tasks with intelligent AI-powered prioritization and scheduling. This guide will get you up and running in under 30 minutes.

**Key Features**:
- User registration and secure authentication
- Multi-device task synchronization
- AI Strategist for intelligent task prioritization
- AI Timekeeper for schedule optimization
- Responsive design for desktop, tablet, and mobile

---

## Prerequisites

### System Requirements

Before starting, ensure you have the following installed:

- **Python 3.13+** ([Download](https://www.python.org/downloads/))
- **Node.js 20+ LTS** ([Download](https://nodejs.org/))
- **pnpm** (Node package manager):
  ```bash
  npm install -g pnpm
  ```
- **UV** (Python package manager):
  ```bash
  # macOS/Linux
  curl -LsSf https://astral.sh/uv/install.sh | sh

  # Windows (PowerShell)
  powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
- **Git** ([Download](https://git-scm.com/downloads))

### External Accounts

- **Neon Account** (free tier): [https://neon.tech](https://neon.tech) - for serverless PostgreSQL database

### Verify Installation

```bash
python --version    # Should be 3.13 or higher
node --version      # Should be 20 or higher
pnpm --version      # Should be 8 or higher
uv --version        # Should be 0.4 or higher
git --version       # Any recent version
```

---

## Step 1: Clone Repository and Checkout Branch

```bash
# Clone the repository
git clone <repository-url>
cd StudyFlow

# Checkout the web platform migration branch
git checkout 002-web-platform-migration
```

---

## Step 2: Database Setup (Neon PostgreSQL)

### Create Neon Project

1. Sign up at [https://neon.tech](https://neon.tech) (free tier is sufficient)
2. Create a new project:
   - Click "New Project"
   - Choose database region closest to you
   - Note your **Project ID**
3. Create a branch (optional, for development):
   - Use "main" branch for development, or create "dev" branch for isolated testing
4. Copy your **Connection String**:
   - From your Neon dashboard, copy the connection string that looks like:
     ```
     postgresql://username:password@hostname/dbname
     ```

### Store Connection String

You'll use this in Step 3 and Step 4 to configure both backend and frontend environments.

---

## Step 3: Backend Setup (FastAPI + SQLModel)

### Navigate to Backend Directory

```bash
cd backend
```

### Create Environment Configuration

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

### Configure Backend Environment Variables

Edit `.env` with your configuration:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@hostname/dbname

# JWT Security (change to a strong random secret in production)
JWT_SECRET_KEY=your-super-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS Configuration (for development)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Application Settings
API_TITLE=StudyFlow API
API_VERSION=1.0.0
DEBUG=True
```

**Security Note**: In production, generate a cryptographically secure secret:
```bash
# Generate a secure JWT secret
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Install Dependencies

```bash
uv sync
```

This installs all backend dependencies specified in `pyproject.toml`.

### Run Database Migrations

```bash
uv run alembic upgrade head
```

This creates all required database tables (users, tasks, courses, activity_stream entries, etc.).

### Verify Database Connection (Optional)

```bash
# Test database connectivity
uv run python -c "from app.core.database import engine; print('Database connection successful!')"
```

### Start Backend Development Server

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Access**: Backend API documentation available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

**Keep this terminal open** (Ctrl+C to stop)

---

## Step 4: Frontend Setup (Next.js + React)

### Open New Terminal Window

Navigate to frontend directory:

```bash
cd frontend
```

### Create Environment Configuration

Copy `.env.local.example` to `.env.local`:

```bash
cp .env.local.example .env.local
```

### Configure Frontend Environment Variables

Edit `.env.local` with your configuration:

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000

# Better Auth Configuration
NEXT_PUBLIC_APP_URL=http://localhost:3000

# Feature Flags
NEXT_PUBLIC_ENABLE_TIMEKEEPER=true
NEXT_PUBLIC_ENABLE_ACTIVITY_STREAM=true
```

### Install Dependencies

```bash
pnpm install
```

### Start Frontend Development Server

```bash
pnpm dev
```

**Expected Output**:
```
▲ Next.js 16.0.0
- Local:        http://localhost:3000
- Environments: .env.local

✓ Ready in 2.5s
```

**Access**: Frontend available at http://localhost:3000

**Keep this terminal open** (Ctrl+C to stop)

---

## Step 5: Verify Installation

### Check Backend Health

```bash
curl http://localhost:8000/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-12-16T10:30:00Z"
}
```

### Check Frontend Loading

Open your browser:
- **Frontend**: http://localhost:3000
- **Backend API Docs**: http://localhost:8000/docs

You should see:
1. Frontend loads the StudyFlow login page
2. Backend Swagger UI shows all API endpoints

### Test Registration and Login

1. Click "Sign Up" on the frontend login page
2. Register with test credentials:
   ```
   Email: student@example.com
   Password: TestPassword123!
   ```
3. After registration, you should be logged in and see the dashboard
4. Try creating a test task:
   - Click "Add Task"
   - Fill in task details (title, description, due date, course)
   - Click "Create"
5. Verify the task appears in your task list

---

## Step 6: Run Tests

### Backend Tests

In the backend directory:

```bash
cd backend

# Run all tests
uv run pytest

# Run with coverage report
uv run pytest --cov=app --cov-report=html

# Run specific test file
uv run pytest tests/unit/test_auth.py -v

# Run tests matching pattern
uv run pytest -k "test_create_task" -v
```

**View Coverage Report**:
```bash
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

### Frontend Tests

In the frontend directory:

```bash
cd frontend

# Run unit and integration tests
pnpm test

# Run tests in watch mode
pnpm test:watch

# Run E2E tests
pnpm test:e2e

# Run E2E tests with UI
pnpm test:e2e:ui
```

### Expected Test Results

- Backend: All tests passing with >80% coverage
- Frontend: All tests passing
- E2E: Registration, login, task creation, and task viewing workflows functional

---

## Development Workflow

### Hot Reload

Both backend and frontend support hot reload:

- **Backend**: Uvicorn automatically reloads when Python files change
- **Frontend**: Next.js automatically reloads when JavaScript/TypeScript/CSS files change

### Making API Requests from Frontend

The frontend automatically injects JWT tokens from cookies into all API requests:

```typescript
// Example: Creating a task from frontend
const response = await axios.post('/api/tasks', {
  title: 'Study for exam',
  description: 'Prepare for CS 101 midterm',
  due_date: '2025-12-20',
  course_id: 1,
  priority: 'high'
});
```

### Debugging

**Backend**:
```bash
# Use Python debugger (pdb)
uv run python -m pdb app/main.py

# Or use print debugging (logs appear in terminal)
```

**Frontend**:
```bash
# Use browser DevTools (F12)
# Console tab for JavaScript errors
# Network tab for API calls
# Application tab for stored tokens
```

---

## Project Structure

```
StudyFlow/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application entry point
│   │   ├── core/
│   │   │   ├── config.py           # Configuration management
│   │   │   ├── database.py         # SQLModel database setup
│   │   │   ├── security.py         # JWT and password utilities
│   │   │   └── constants.py        # Application constants
│   │   ├── models/
│   │   │   ├── user.py             # User model + schema
│   │   │   ├── task.py             # Task model + schema
│   │   │   ├── course.py           # Course model + schema
│   │   │   └── activity.py         # Activity stream model
│   │   ├── routes/
│   │   │   ├── auth.py             # Authentication endpoints
│   │   │   ├── tasks.py            # Task CRUD endpoints
│   │   │   ├── courses.py          # Course endpoints
│   │   │   ├── strategist.py       # Strategist AI endpoints
│   │   │   └── timekeeper.py       # Timekeeper AI endpoints
│   │   ├── services/
│   │   │   ├── auth_service.py     # Authentication logic
│   │   │   ├── task_service.py     # Task business logic
│   │   │   ├── strategist_service.py  # Strategist AI logic
│   │   │   └── timekeeper_service.py  # Timekeeper AI logic
│   │   └── dependencies/
│   │       └── auth.py             # Dependency injection for auth
│   ├── tests/
│   │   ├── unit/                   # Unit tests
│   │   ├── integration/            # Integration tests
│   │   └── contract/               # Contract tests
│   ├── migrations/
│   │   ├── versions/               # Alembic migration files
│   │   └── env.py
│   ├── pyproject.toml              # Python dependencies + config
│   ├── .env.example                # Environment template
│   └── .env                        # Local configuration (gitignored)
│
├── frontend/
│   ├── app/
│   │   ├── layout.tsx              # Root layout
│   │   ├── page.tsx                # Home page
│   │   ├── (auth)/
│   │   │   ├── login/page.tsx      # Login page
│   │   │   ├── signup/page.tsx     # Registration page
│   │   │   └── logout/page.tsx     # Logout handler
│   │   └── (dashboard)/
│   │       ├── layout.tsx          # Dashboard layout
│   │       ├── page.tsx            # Main dashboard
│   │       ├── tasks/page.tsx      # Task management
│   │       ├── strategist/page.tsx # Strategist insights
│   │       └── activity/page.tsx   # Activity stream
│   ├── components/
│   │   ├── auth/                   # Auth components
│   │   ├── task/                   # Task components
│   │   ├── dashboard/              # Dashboard components
│   │   └── ui/                     # shadcn/ui components
│   ├── lib/
│   │   ├── api-client.ts           # Axios HTTP client
│   │   ├── auth.ts                 # Better Auth setup
│   │   └── validators.ts           # Zod schema validators
│   ├── store/
│   │   ├── auth-store.ts           # Zustand auth state
│   │   └── task-store.ts           # Zustand task state
│   ├── styles/
│   │   └── globals.css             # Global styles + Tailwind
│   ├── package.json                # Node dependencies
│   ├── .env.local.example          # Environment template
│   ├── .env.local                  # Local configuration (gitignored)
│   └── next.config.js              # Next.js configuration
│
├── specs/
│   └── 002-web-platform-migration/
│       ├── spec.md                 # Feature specification
│       ├── plan.md                 # Implementation plan
│       ├── quickstart.md           # This file
│       └── checklists/
│           └── requirements.md     # Requirement checklist
│
└── README.md                       # Project overview
```

---

## Troubleshooting

### Python/Backend Issues

#### "Python 3.13+ not found"

**Problem**: `python --version` shows older Python version

**Solution**:
```bash
# macOS with Homebrew
brew install python@3.13
python3.13 --version

# Linux (Ubuntu/Debian)
sudo apt update
sudo apt install python3.13 python3.13-venv

# Windows
# Download from python.org and add to PATH
# Verify: python --version
```

#### "UV not found"

**Problem**: `uv: command not found`

**Solution**:
```bash
# Reinstall UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH (if needed)
export PATH="$HOME/.cargo/bin:$PATH"  # Linux/macOS
# Windows: Usually automatic; restart terminal

# Verify
uv --version
```

#### Database Connection Error

**Problem**: `OperationalError: could not connect to server`

**Solution**:
1. Verify DATABASE_URL in `.env` is correct
2. Test Neon credentials:
   ```bash
   psql postgresql://username:password@hostname/dbname
   # Should connect successfully
   ```
3. Check network connectivity to Neon:
   ```bash
   curl -v https://hostname:5432  # May show connection refused, that's okay
   ```
4. If using Neon free tier, ensure project is not paused:
   - Log in to Neon dashboard
   - Check project status
   - Unpause if needed

#### Alembic Migration Failed

**Problem**: `sqlalchemy.exc.ProgrammingError: ...`

**Solution**:
```bash
# Reset database (WARNING: loses all data)
# Only use in development!
uv run alembic downgrade base
uv run alembic upgrade head

# Or, if migrations are stuck:
# 1. Delete and recreate Neon project
# 2. Update DATABASE_URL in .env
# 3. Run migrations again
```

#### Port 8000 Already in Use

**Problem**: `Address already in use: ('0.0.0.0', 8000)`

**Solution**:
```bash
# macOS/Linux: Find process using port 8000
lsof -i :8000
# Kill process
kill -9 <PID>

# Windows: Find process using port 8000
netstat -ano | findstr :8000
# Kill process
taskkill /PID <PID> /F

# Or use different port
uv run uvicorn app.main:app --reload --port 8001
```

### Node.js/Frontend Issues

#### "Node.js 20+ not found"

**Problem**: `node --version` shows older version

**Solution**:
```bash
# macOS with Homebrew
brew install node@20

# Linux (Ubuntu/Debian) using NodeSource
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Windows
# Download from nodejs.org and install
# Verify: node --version
```

#### "pnpm not found"

**Problem**: `pnpm: command not found`

**Solution**:
```bash
# Install pnpm globally
npm install -g pnpm

# Verify
pnpm --version

# Or use with npx
npx pnpm install
```

#### Port 3000 Already in Use

**Problem**: `Error: listen EADDRINUSE: address already in use :::3000`

**Solution**:
```bash
# macOS/Linux: Find process using port 3000
lsof -i :3000
kill -9 <PID>

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or use different port
pnpm dev -- -p 3001
```

#### Dependencies Installation Fails

**Problem**: `pnpm install` fails with permission or network errors

**Solution**:
```bash
# Clear pnpm cache
pnpm store prune

# Reinstall dependencies
rm -rf node_modules pnpm-lock.yaml  # Linux/macOS
rmdir /s node_modules & del pnpm-lock.yaml  # Windows
pnpm install

# If still failing, try npm
npm install
```

### Authentication Issues

#### "Invalid credentials" after registration

**Problem**: Registration succeeds but login fails

**Solution**:
1. Verify password was saved correctly:
   ```bash
   # Check user exists in database
   cd backend
   uv run python -c "
   from app.core.database import SessionLocal
   from app.models.user import User
   db = SessionLocal()
   user = db.query(User).filter(User.email == 'student@example.com').first()
   print(f'User exists: {user is not None}')
   "
   ```
2. Ensure JWT_SECRET_KEY is set consistently (same in both registration and login)
3. Try creating account again with simpler password

#### "JWT token expired" when using app

**Problem**: Logged in but get 401 errors

**Solution**:
1. Check frontend stores token in cookies:
   - Open browser DevTools (F12)
   - Go to Application → Cookies
   - Look for `accessToken` and `refreshToken`
2. If tokens not present, ensure login saved them
3. Refresh page to get new token
4. If still failing, clear cookies and log in again:
   ```javascript
   // In browser console
   document.cookie.split(';').forEach(c => {
     const key = c.split('=')[0].trim();
     document.cookie = `${key}=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;`;
   });
   ```

### CORS/API Errors

#### "CORS error: Access-Control-Allow-Origin"

**Problem**: Frontend can't reach backend API

**Solution**:
1. Ensure both frontend and backend are running
2. Check ALLOWED_ORIGINS in backend `.env`:
   ```env
   ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
   ```
3. Verify frontend NEXT_PUBLIC_API_URL in `.env.local`:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```
4. Restart both servers after changing config:
   ```bash
   # Backend terminal
   Ctrl+C
   uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

   # Frontend terminal
   Ctrl+C
   pnpm dev
   ```

#### "API returns 500 Internal Server Error"

**Problem**: Backend crashes when making requests

**Solution**:
1. Check backend terminal for error stack trace
2. Review logs for database errors, validation failures, etc.
3. Common causes:
   - Database connection lost (check DATABASE_URL)
   - Validation error in request body (check API docs at localhost:8000/docs)
   - Missing environment variable
4. Test endpoint with curl:
   ```bash
   curl -X POST http://localhost:8000/api/tasks \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -d '{"title":"Test","due_date":"2025-12-20"}'
   ```

---

## Reset Database

If you need to start fresh (development only):

### Option 1: Via Alembic (keeps data structure)

```bash
cd backend
uv run alembic downgrade base
uv run alembic upgrade head
```

### Option 2: Via Neon Console (complete reset)

1. Go to Neon dashboard
2. Delete current database
3. Create new database
4. Update DATABASE_URL in `.env`
5. Run migrations:
   ```bash
   uv run alembic upgrade head
   ```

### Option 3: Drop All Tables (if migrations stuck)

```bash
cd backend
uv run python -c "
from app.core.database import Base, engine
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
"
uv run alembic stamp head  # Mark current as baseline
```

---

## View Logs

### Backend Logs

All logs appear in the terminal running the backend:
```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Common log levels:
- `INFO`: Normal operation
- `WARNING`: Potential issues (unused dependencies, etc.)
- `ERROR`: Exceptions and failures

### Frontend Logs

Check browser console for frontend logs:
1. Open DevTools (F12)
2. Go to Console tab
3. Look for errors (red), warnings (yellow), or info (blue)

### Database Logs

To view Neon database activity:
1. Log in to Neon dashboard
2. Go to your project
3. Click "Activity" tab (if available)

---

## Next Steps

1. **Explore the Dashboard**: Create 5-10 sample tasks with varying due dates and priorities
2. **Test Strategist**: Watch how The Strategist AI prioritizes your tasks
3. **Test Multi-Device Access**: Log in from desktop and mobile, verify tasks sync
4. **Run Tests**: Execute `pytest` and `pnpm test` to verify everything works
5. **Read the Specs**:
   - [spec.md](./spec.md) - Feature requirements and user stories
   - [plan.md](./plan.md) - Technical architecture and design decisions
6. **Try Hot Reload**: Modify a task in the UI, watch frontend update instantly
7. **Check API Documentation**: Visit http://localhost:8000/docs to explore all endpoints

---

## Performance Tips

### Backend Optimization

1. **Use database indexes** (already configured for common queries)
2. **Implement caching** for AI agent results (TODO: add Redis in future)
3. **Batch operations** when possible
4. **Monitor query performance** with Alembic timing

### Frontend Optimization

1. **Leverage Next.js caching**: Server Components cache automatically
2. **Use Client Components sparingly**: Only where interactivity needed
3. **Defer AI agent requests**: Load recommendations in background
4. **Implement pagination** for large task lists (future feature)

---

## Common Commands Reference

### Backend Commands

```bash
cd backend

# Start development server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run all tests
uv run pytest

# Run tests with coverage
uv run pytest --cov=app --cov-report=html

# Run type checking
uv run mypy app/

# Format code
uv run ruff format app/

# Lint code
uv run ruff check app/

# Create new migration
uv run alembic revision --autogenerate -m "Add new field"

# Apply migrations
uv run alembic upgrade head

# Rollback migration
uv run alembic downgrade -1

# Check migration status
uv run alembic current
```

### Frontend Commands

```bash
cd frontend

# Start development server
pnpm dev

# Build for production
pnpm build

# Run production build locally
pnpm start

# Run tests
pnpm test

# Run E2E tests
pnpm test:e2e

# Lint code
pnpm lint

# Format code
pnpm format

# Type check
pnpm type-check

# Check bundle size
pnpm analyze
```

---

## Support and Resources

- **Documentation**: See [spec.md](./spec.md) for detailed feature requirements
- **Architecture**: See [plan.md](./plan.md) for technical design decisions
- **API Docs**: http://localhost:8000/docs (Swagger UI, when backend running)
- **Next.js Docs**: https://nextjs.org/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Neon Docs**: https://neon.tech/docs/

---

## Phase II Preview

After completing Phase 2, StudyFlow will add:
- Email verification and password reset
- Two-factor authentication (2FA)
- Advanced calendar visualization
- Task sharing and collaboration
- Real-time notifications
- Export functionality (CSV, PDF)
- Advanced analytics dashboard

Stay tuned!
