# StudyFlow Authentication Implementation

This document describes the complete authentication system implementation for the StudyFlow frontend application.

## Overview

The authentication system uses JWT tokens stored in HTTP-only cookies, with a Zustand store for state management and Next.js middleware for route protection.

## Architecture

### Key Components

1. **Authentication Store** (`lib/stores/auth-store.ts`)
   - Zustand store with persistence
   - Manages user state and authentication status
   - Provides methods for register, login, logout, and token refresh

2. **API Layer** (`lib/api/auth.ts`)
   - Handles all authentication API calls
   - Integrates with backend at `/api/v1/auth/*`
   - Returns properly typed responses

3. **Validation Layer** (`lib/validation/auth-validation.ts`)
   - Zod schemas for form validation
   - Email and password validation rules
   - Password strength calculator

4. **UI Components** (`components/auth/`)
   - `PasswordInput`: Password field with show/hide toggle
   - `PasswordStrength`: Visual password strength indicator
   - `ErrorMessage`: Styled error message display

5. **Pages**
   - `app/(auth)/register/page.tsx`: User registration
   - `app/(auth)/login/page.tsx`: User login with redirect support
   - `app/(auth)/reset-password/page.tsx`: Placeholder for password reset
   - `app/(dashboard)/`: Protected dashboard pages

6. **Middleware** (`middleware.ts`)
   - Protects dashboard routes
   - Redirects unauthenticated users to login
   - Handles token refresh for expired access tokens
   - Redirects authenticated users away from auth pages

## Authentication Flow

### Registration Flow

1. User fills registration form with email and password
2. Form validates with Zod schema (email format, password strength)
3. On submit, `auth-store.register()` calls API
4. Backend creates user and sets HTTP-only cookies
5. User state updated in Zustand store
6. User redirected to dashboard

### Login Flow

1. User enters email and password
2. Form validates credentials
3. On submit, `auth-store.login()` calls API
4. Backend validates credentials and sets cookies
5. User state updated in store
6. User redirected to intended page or dashboard

### Token Refresh Flow

1. Middleware detects expired access token on protected route
2. Attempts to refresh using refresh token cookie
3. If successful, new access token set and request continues
4. If failed, user redirected to login with session_expired flag

### Logout Flow

1. User clicks logout button in profile page
2. Confirmation dialog appears
3. On confirm, `auth-store.logout()` calls API
4. Backend clears authentication cookies
5. User state cleared from store
6. User redirected to login page

## Route Protection

### Public Routes (No Authentication Required)
- `/` - Home page
- `/login` - Login page
- `/register` - Registration page
- `/reset-password` - Password reset page

### Protected Routes (Authentication Required)
- `/dashboard` - Dashboard home
- `/dashboard/tasks` - Task management
- `/dashboard/courses` - Course management
- `/dashboard/analytics` - Progress analytics
- `/dashboard/settings` - User settings
- `/dashboard/profile` - User profile and logout

### Redirect Behavior
- Unauthenticated users accessing protected routes → Login with redirect URL
- Authenticated users accessing auth pages → Dashboard

## Password Requirements

Passwords must meet the following criteria:
- Minimum 8 characters
- At least one uppercase letter (A-Z)
- At least one lowercase letter (a-z)
- At least one number (0-9)
- At least one special character (!@#$%^&*...)

## State Management

### Zustand Store Structure

```typescript
interface AuthState {
  user: User | null
  isLoading: boolean
  isAuthenticated: boolean
  error: string | null

  // Actions
  setUser: (user: User | null) => void
  clearUser: () => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
  register: (data: RegisterRequest) => Promise<void>
  login: (data: LoginRequest) => Promise<void>
  logout: () => Promise<void>
  refreshToken: () => Promise<void>
  fetchCurrentUser: () => Promise<void>
}
```

### Persistence
- User data persisted to localStorage with key `auth-storage`
- Only `user` and `isAuthenticated` fields are persisted
- Loading and error states are not persisted

## Error Handling

### Form Validation Errors
- Displayed inline below input fields
- Styled with red text and error icon
- Triggered on blur and submit

### API Errors
- Displayed at top of form in ErrorMessage component
- User-friendly messages extracted from backend responses
- Loading states prevent multiple submissions

### Common Error Messages
- "Invalid email or password" - Login with wrong credentials
- "Email already registered" - Registration with existing email
- "Session expired. Please log in again." - Token refresh failure
- Network errors - Connection issues with backend

## API Integration

### Backend Endpoints
All endpoints are prefixed with `/api/v1/auth/`

- `POST /register` - Create new user account
- `POST /login` - Authenticate user
- `POST /logout` - End user session
- `POST /refresh` - Refresh access token
- `GET /me` - Get current user profile (future)

### Request/Response Format
See `specs/002-web-platform-migration/contracts/auth-api.md` for detailed API contracts.

## Security Considerations

1. **HTTP-Only Cookies**: Tokens stored in HTTP-only cookies prevent XSS attacks
2. **SameSite Strict**: Prevents CSRF attacks
3. **Secure Flag**: Cookies only transmitted over HTTPS in production
4. **Token Refresh**: Short-lived access tokens (15 min) with longer refresh tokens (7 days)
5. **Middleware Protection**: Server-side route protection before page render

## Development Setup

### Environment Variables
Create `.env.local` in frontend directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Running the Application

1. Start backend server on port 8000
2. Install frontend dependencies: `pnpm install`
3. Run development server: `pnpm dev`
4. Navigate to `http://localhost:3000`

## Testing

### Manual Testing Checklist
- [ ] Register new user with valid credentials
- [ ] Register with invalid email format (should show error)
- [ ] Register with weak password (should show error)
- [ ] Register with mismatched passwords (should show error)
- [ ] Login with valid credentials
- [ ] Login with invalid credentials (should show error)
- [ ] Access protected route without authentication (should redirect to login)
- [ ] Access login/register while authenticated (should redirect to dashboard)
- [ ] Logout from profile page
- [ ] Token refresh on protected route access

### Unit Tests (To Be Implemented)
- Auth store actions (register, login, logout)
- Validation schemas (email, password)
- Password strength calculator

### Integration Tests (To Be Implemented)
- Full login flow
- Full registration flow
- Protected route access

### E2E Tests (To Be Implemented)
- Complete user journey from registration to logout
- Error handling scenarios
- Token refresh flow

## Future Enhancements

1. **Email Verification**: Verify user email addresses
2. **Password Reset**: Implement forgot password flow
3. **Two-Factor Authentication**: Add 2FA support
4. **Session Management**: View and revoke active sessions
5. **OAuth Integration**: Social login (Google, GitHub)
6. **Remember Me**: Extended session duration option

## File Structure

```
frontend/
├── app/
│   ├── (auth)/                     # Public auth pages
│   │   ├── login/page.tsx
│   │   ├── register/page.tsx
│   │   └── reset-password/page.tsx
│   └── (dashboard)/                # Protected dashboard pages
│       ├── layout.tsx              # Dashboard layout with navigation
│       ├── page.tsx                # Dashboard home
│       └── profile/page.tsx        # User profile and logout
├── components/
│   ├── auth/                       # Auth-specific components
│   │   ├── password-input.tsx
│   │   ├── password-strength.tsx
│   │   ├── error-message.tsx
│   │   └── index.ts
│   └── ui/                         # shadcn/ui components
├── lib/
│   ├── api/
│   │   ├── client.ts               # Axios client with interceptors
│   │   └── auth.ts                 # Auth API functions
│   ├── stores/
│   │   └── auth-store.ts           # Zustand auth store
│   ├── validation/
│   │   └── auth-validation.ts      # Zod validation schemas
│   └── utils.ts                    # Utility functions
└── middleware.ts                   # Route protection and token refresh
```

## Troubleshooting

### "Cannot read property 'email' of null"
- User state not loaded yet. Use loading states or null checks.

### "Access token expired"
- Token refresh should happen automatically. Check middleware configuration.

### "CORS error"
- Ensure backend CORS is configured to allow `http://localhost:3000`
- Verify `withCredentials: true` in API client

### Redirect loop
- Check middleware logic for protected/public route configuration
- Verify auth storage persistence is working

### "Registration failed" or "Login failed"
- Check backend is running on correct port
- Verify API endpoints match backend implementation
- Check browser network tab for actual error responses

## Support

For issues or questions:
1. Check this documentation first
2. Review API contracts in `specs/002-web-platform-migration/contracts/auth-api.md`
3. Check backend authentication implementation
4. Review middleware and store logic for route protection issues
