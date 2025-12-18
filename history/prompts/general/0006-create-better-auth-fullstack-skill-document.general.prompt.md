---
id: 0006
title: Create Better Auth Full-Stack Implementation Skill Document
stage: general
date: 2025-12-15
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: 001-studyflow-ai-companion
user: user
command: null
labels: ["skill-document", "authentication", "better-auth", "fastapi", "nextjs", "full-stack"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/better-auth-fullstack.md
tests:
  - none
---

## Prompt

Create a comprehensive skill document for implementing authentication using Better Auth in full-stack applications (FastAPI backend + Next.js frontend).

The skill should cover:

**Backend Setup (FastAPI + Python):**
- Installing and configuring Better Auth Python SDK
- User model with authentication fields (email, hashed_password, is_active, is_verified)
- Password hashing with bcrypt/Argon2
- JWT token generation and validation (access + refresh tokens)
- Authentication dependencies (get_current_user, require_auth)
- Protected route patterns
- Token refresh endpoint implementation

**Authentication Endpoints:**
- User registration with email validation
- Login with credentials (email/password)
- Logout and token invalidation
- Token refresh flow
- Password reset request and confirmation
- Email verification flow
- Social OAuth providers (Google, GitHub) if applicable

**Frontend Setup (Next.js):**
- Better Auth client configuration
- Authentication context provider
- Protected route middleware
- Login and registration forms
- Token storage (HTTP-only cookies vs localStorage)
- Automatic token refresh logic
- Handling authentication errors

**Session Management:**
- Creating and managing user sessions
- Token expiration handling
- Refresh token rotation
- Logout from all devices
- Session persistence across page reloads

**Authorization Patterns:**
- Role-based access control (RBAC)
- Permission checking on routes
- Conditional UI rendering based on auth state
- Protected API calls with token injection

**Security Best Practices:**
- HTTP-only cookies for token storage
- CSRF protection
- Rate limiting on auth endpoints
- Secure password requirements
- Account lockout after failed attempts
- Audit logging for auth events

**User Profile Management:**
- Get current user profile
- Update profile information
- Change password with old password verification
- Delete account
- Manage email preferences

**Common Integration Patterns:**
- Authentication flow in Next.js App Router
- Server Component user data fetching
- Client Component auth state
- API route protection
- Redirecting unauthenticated users
- Loading states during auth checks

**Error Handling:**
- Invalid credentials responses
- Expired token handling
- Network error recovery
- Validation error display
- User-friendly error messages

Provide complete, working examples for:
1. Complete registration flow (backend + frontend)
2. Login flow with token management
3. Protected page in Next.js
4. Protected API endpoint in FastAPI
5. Token refresh implementation
6. Password reset flow

Include TypeScript types for frontend and Python type hints for backend. Show common pitfalls and security considerations.

Target audience: Full-stack developers implementing authentication in FastAPI + Next.js applications.

## Response snapshot

Created comprehensive Better Auth skill document at `.claude/skills/better-auth-fullstack.md` covering full-stack authentication implementation.

**Document Structure:**
- 18 major sections with detailed subsections
- Complete table of contents for easy navigation
- Backend and frontend implementation patterns
- Security best practices and common pitfalls
- Decision trees for architecture choices
- Complete working examples

**Backend Coverage (FastAPI):**
- Project structure and configuration setup
- User model with SQLModel including authentication fields, OAuth support, and security features
- Password hashing with both bcrypt and Argon2 options
- Password validation with strength requirements
- JWT token creation, validation, and refresh token rotation
- Complete authentication endpoints (register, login, logout, refresh, email verification, password reset)
- Authentication dependencies (get_current_user, get_current_verified_user, get_current_superuser)
- Account lockout implementation after failed attempts
- Rate limiting setup with slowapi

**Frontend Coverage (Next.js):**
- Project structure for App Router
- API client setup with axios and automatic token refresh interceptor
- Auth API functions (register, login, logout, getCurrentUser, refreshAccessToken)
- Zustand auth store for state management
- AuthProvider context for application-wide auth state
- Token storage strategies (HTTP-only cookies vs localStorage)
- Protected route components and middleware
- Complete login and registration form examples

**Authorization Patterns:**
- Role-based access control (RBAC) with user roles
- Permission-based authorization with junction tables
- Frontend authorization with ProtectedRoute component
- Edge middleware for route protection

**Security Best Practices:**
- Secure password storage (bcrypt/Argon2)
- JWT token security with short expiration
- HTTP-only cookies for token storage
- CORS configuration
- Rate limiting on auth endpoints
- Input validation with Pydantic
- SQL injection prevention with ORM
- CSRF protection

**User Profile Management:**
- Get current user profile
- Update profile information
- Change password with verification
- Delete account (soft delete)

**Complete Examples:**
1. Registration flow with email verification (backend + frontend)
2. Login flow with account lockout
3. Token refresh implementation
4. Password reset flow (request + confirm)
5. Protected dashboard page
6. Protected API endpoint
7. OAuth integration (Google)

**Error Handling:**
- Standard error response schemas
- Validation exception handler
- Frontend error utilities (getErrorMessage, getFieldErrors)
- User-friendly error display

**Additional Features:**
- OAuth integration examples (Google)
- Session management strategies
- Common pitfalls to avoid (8 examples with ✅/❌)
- Decision trees for token storage, authentication flow, and session management

## Outcome

- ✅ Impact: Created comprehensive 2000+ line skill document covering full-stack authentication implementation with Better Auth for FastAPI + Next.js applications
- 🧪 Tests: None (documentation task)
- 📁 Files: Created `.claude/skills/better-auth-fullstack.md`
- 🔁 Next prompts: Could extend with MFA implementation, WebAuthn/passkeys, or social auth providers beyond Google
- 🧠 Reflection: Document follows established pattern from existing skill documents (fastapi-rest-api-design.md, nextjs-app-router.md) with comprehensive examples, decision trees, and security best practices

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A (documentation task)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Could add MFA/2FA section, WebAuthn implementation, or more OAuth providers
