# Authentication Quick Start Guide

## Prerequisites

1. Backend server running on `http://localhost:8000`
2. Backend auth endpoints implemented at `/api/v1/auth/*`
3. Node.js 20+ and pnpm 9+ installed

## Setup

### 1. Install Dependencies (if not already done)

```bash
cd frontend
pnpm install
```

### 2. Configure Environment

Create `.env.local` file in the frontend directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Start Development Server

```bash
pnpm dev
```

The frontend will be available at `http://localhost:3000`

## Testing the Authentication Flow

### Test Registration (New User)

1. Navigate to: `http://localhost:3000/register`

2. Enter test credentials:
   - Email: `student@university.edu`
   - Password: `TestPass123!`
   - Confirm Password: `TestPass123!`

3. Click "Create account"

4. Expected result:
   - Redirected to `/dashboard`
   - Welcome message displayed
   - User info visible in sidebar

### Test Login (Existing User)

1. Navigate to: `http://localhost:3000/login`

2. Enter credentials:
   - Email: `student@university.edu`
   - Password: `TestPass123!`

3. Click "Sign in"

4. Expected result:
   - Redirected to `/dashboard`
   - User session restored

### Test Protected Routes

1. Open new incognito/private window

2. Navigate to: `http://localhost:3000/dashboard`

3. Expected result:
   - Redirected to `/login?redirect=/dashboard`
   - Info message: "Please sign in to continue to your requested page"

4. Login with credentials

5. Expected result:
   - Redirected back to `/dashboard`

### Test Logout

1. While logged in, navigate to: `http://localhost:3000/dashboard/profile`

2. Click "Sign Out" button

3. Click "Yes, Sign Out" in confirmation dialog

4. Expected result:
   - Redirected to `/login`
   - Cookies cleared
   - Cannot access protected routes

## Common Testing Scenarios

### Invalid Registration

Try these to verify validation:

**Weak Password**:
- Password: `test123` (should fail - no uppercase or special character)
- Expected: Error message and red strength indicator

**Invalid Email**:
- Email: `notanemail` (should fail - invalid format)
- Expected: "Please enter a valid email address"

**Password Mismatch**:
- Password: `TestPass123!`
- Confirm: `TestPass123!!!!`
- Expected: "Passwords don't match"

### Invalid Login

**Wrong Password**:
- Email: `student@university.edu`
- Password: `WrongPassword123!`
- Expected: "Invalid email or password"

**Unregistered Email**:
- Email: `notregistered@university.edu`
- Password: `TestPass123!`
- Expected: "Email not found. Please register first or check email spelling."

## Verifying Cookies

### Browser DevTools (Chrome/Edge/Firefox)

1. Login successfully

2. Open DevTools (F12)

3. Go to Application/Storage tab

4. Navigate to Cookies → `http://localhost:3000`

5. Verify presence of:
   - `access_token` (HttpOnly, SameSite=Strict)
   - `refresh_token` (HttpOnly, SameSite=Strict)
   - `auth-storage` (contains user data as JSON)

### Verify Cookie Attributes

- `HttpOnly`: Should be checked (prevents JavaScript access)
- `Secure`: Should be unchecked in dev (checked in production)
- `SameSite`: Should be "Strict"
- `Path`: Should be "/"

## API Request Verification

### Network Tab Inspection

1. Open DevTools → Network tab

2. Register or login

3. Inspect the request to `/api/v1/auth/register` or `/api/v1/auth/login`

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "email": "student@university.edu",
  "password": "TestPass123!"
}
```

**Response Status**: `200 OK` or `201 Created`

**Response Headers**:
```
Set-Cookie: access_token=...; HttpOnly; Secure; SameSite=Strict; Path=/
Set-Cookie: refresh_token=...; HttpOnly; Secure; SameSite=Strict; Path=/
```

**Response Body**:
```json
{
  "id": "user_123abc",
  "email": "student@university.edu",
  "created_at": "2025-12-16T14:30:00Z",
  "message": "Login successful"
}
```

## Troubleshooting

### Problem: "Network Error" on login/register

**Solution**:
1. Verify backend is running: `curl http://localhost:8000/health`
2. Check CORS configuration in backend
3. Verify `NEXT_PUBLIC_API_URL` in `.env.local`

### Problem: "CORS error" in browser console

**Backend Fix** (FastAPI):
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Problem: Redirect loop on login

**Check**:
1. Verify cookies are being set (check DevTools → Application → Cookies)
2. Verify `access_token` cookie is present after login
3. Check middleware.ts logic for route protection

### Problem: "User is null" on dashboard

**Check**:
1. Verify user data in `localStorage` key `auth-storage`
2. Check if cookies are present
3. Refresh page to trigger store hydration

### Problem: Cannot logout

**Check**:
1. Verify logout endpoint `/api/v1/auth/logout` is implemented
2. Check network tab for logout request status
3. Verify cookies are cleared after logout

## Mobile Testing

### Responsive Design Check

1. Open DevTools (F12)

2. Click device toolbar icon (Ctrl+Shift+M)

3. Select mobile device preset (e.g., iPhone 12 Pro)

4. Test flows:
   - Registration form fits on screen
   - Login form accessible
   - Dashboard sidebar becomes hamburger menu
   - All buttons are tappable (min 44x44px)

## Performance Check

### Lighthouse Audit

1. Open DevTools → Lighthouse tab

2. Select categories: Performance, Accessibility, Best Practices

3. Click "Analyze page load"

4. Expected scores:
   - Performance: 90+
   - Accessibility: 95+
   - Best Practices: 95+

## Next Steps After Testing

1. Review `AUTHENTICATION.md` for detailed documentation
2. Review `AUTHENTICATION_IMPLEMENTATION_SUMMARY.md` for implementation details
3. Implement automated tests (unit, integration, E2E)
4. Add email verification feature
5. Add password reset feature

## Support

If you encounter issues:

1. Check browser console for JavaScript errors
2. Check network tab for failed requests
3. Review backend logs for API errors
4. Consult `AUTHENTICATION.md` troubleshooting section
5. Verify all environment variables are set correctly

## Quick Command Reference

```bash
# Start development server
pnpm dev

# Build for production
pnpm build

# Run linter
pnpm lint

# Run type checker
pnpm type-check

# Run tests (when implemented)
pnpm test

# Run E2E tests (when implemented)
pnpm test:e2e
```

## Test User Credentials (Example)

For testing, use these credentials:

**User 1**:
- Email: `alice@university.edu`
- Password: `AliceTest123!`

**User 2**:
- Email: `bob@university.edu`
- Password: `BobTest456!`

**User 3**:
- Email: `charlie@university.edu`
- Password: `CharlieTest789!`

Remember to register these users first before attempting to login.
