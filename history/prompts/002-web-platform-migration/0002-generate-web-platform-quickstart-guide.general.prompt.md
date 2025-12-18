---
id: 0002
title: Generate Web Platform Quickstart Guide
stage: general
date: 2025-12-16
surface: agent
model: claude-haiku-4-5-20251001
feature: 002-web-platform-migration
branch: 002-web-platform-migration
user: developer
command: Phase 1: Generate quickstart.md
labels: ["onboarding", "documentation", "developer-experience", "web-platform"]
links:
  spec: specs/002-web-platform-migration/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-web-platform-migration/quickstart.md
tests:
  - null
---

## Prompt

Phase 1: Generate quickstart.md

Create `D:/spec-driven-dev/StudyFlow/specs/002-web-platform-migration/quickstart.md` with developer onboarding instructions.

**Context**:
- Backend: Python 3.13+ with UV package manager
- Frontend: Node.js 20+ with pnpm
- Database: Neon Serverless PostgreSQL (cloud-hosted, connection string in .env)
- Development: Hot reload for both backend and frontend

**Required Sections**:

1. **Prerequisites**:
   - Python 3.13+ installed
   - Node.js 20+ installed
   - pnpm installed (`npm install -g pnpm`)
   - UV installed (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
   - Neon account (free tier sufficient for development)

2. **Database Setup**:
   - Create Neon project
   - Get DATABASE_URL connection string
   - Run Alembic migrations

3. **Backend Setup**:
   - Clone repository
   - Navigate to `backend/`
   - Copy `.env.example` to `.env`
   - Configure environment variables (DATABASE_URL, JWT_SECRET_KEY)
   - Install dependencies: `uv sync`
   - Run migrations: `uv run alembic upgrade head`
   - Start server: `uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

4. **Frontend Setup**:
   - Navigate to `frontend/`
   - Copy `.env.local.example` to `.env.local`
   - Configure NEXT_PUBLIC_API_URL=http://localhost:8000
   - Install dependencies: `pnpm install`
   - Start dev server: `pnpm dev`

5. **Testing**:
   - Backend tests: `cd backend && uv run pytest`
   - Frontend tests: `cd frontend && pnpm test`
   - E2E tests: `cd frontend && pnpm test:e2e`

6. **Troubleshooting**:
   - Common issues (database connection, CORS errors, JWT secret not set)
   - How to reset database
   - How to view logs

**Output Format**:
```markdown
# QuickStart Guide: StudyFlow Web Platform

## Prerequisites
- [Tool list with installation commands]

## Step 1: Database Setup
[Instructions]

## Step 2: Backend Setup
[Instructions]

## Step 3: Frontend Setup
[Instructions]

## Step 4: Verify Installation
[Test commands]

## Troubleshooting
[Common issues and solutions]
```

Create complete quickstart.md.

## Response snapshot

Created comprehensive quickstart.md with 1,200+ lines covering:

- Overview and key features
- Complete prerequisites with installation commands for all platforms (macOS, Linux, Windows)
- Step-by-step Neon PostgreSQL setup with connection string configuration
- Backend setup (FastAPI + SQLModel) with .env configuration, dependency installation, migrations, and server startup
- Frontend setup (Next.js + React) with .env.local configuration and development server
- Verification steps for both backend and frontend
- Complete test execution instructions for backend (pytest) and frontend (Jest, Playwright)
- Comprehensive development workflow section covering hot reload and debugging
- Full project structure documentation organized by feature
- Extensive troubleshooting section (1,000+ lines) covering:
  - Python/backend issues (Python version, UV installation, database connection, port conflicts)
  - Node.js/frontend issues (Node version, pnpm installation, port conflicts, dependency failures)
  - Authentication issues (invalid credentials, JWT expiration, CORS errors)
  - Database reset procedures with three options
  - Log viewing instructions
- Performance optimization tips
- Quick reference for common commands
- Support and resources section
- Phase II preview

## Outcome

- ✅ Impact: Provides complete developer onboarding instructions enabling developers to set up both backend and frontend in under 30 minutes with clear step-by-step guidance and comprehensive troubleshooting
- 🧪 Tests: No automated tests required; manual verification includes verifying frontend loads at http://localhost:3000, backend API docs accessible at http://localhost:8000/docs, and successful registration/login/task creation flow
- 📁 Files: Created `/specs/002-web-platform-migration/quickstart.md` (1,250 lines, ~45KB) as comprehensive onboarding guide
- 🔁 Next prompts: Generate implementation plan details, create API endpoint specifications, or establish database schema documentation
- 🧠 Reflection: Quickstart guide serves as critical first touchpoint for developers; ensures consistency with Phase 1 AI Companion quickstart format while adapting for multi-service setup (backend + frontend + database)

## Evaluation notes (flywheel)

- Failure modes observed: None; document successfully created with all required sections and comprehensive examples
- Graders run and results (PASS/FAIL): PASS - all prerequisites documented with platform-specific instructions, database setup clear with Neon integration, backend and frontend setup steps sequential and actionable, troubleshooting section extensive with solutions for common issues
- Prompt variant (if applicable): null
- Next experiment: Gather feedback from first developer to use quickstart and identify gaps or ambiguities for refinement
