# Authentication API Contracts

## Overview

The Authentication API handles user registration, login, logout, and token refresh. All authentication uses JWT tokens stored in HTTP-only cookies for security. The API prefix is `/api/v1/`.

### Authentication Flow

1. **Registration**: User creates account with email/password → JWT tokens issued → HTTP-only cookies set
2. **Login**: User submits credentials → JWT tokens validated → tokens stored in HTTP-only cookies
3. **Refresh**: Access token expires → client uses refresh token → new access token issued
4. **Logout**: User initiates logout → cookies cleared → session terminated

---

## Endpoint: POST `/api/v1/auth/register`

**Description**: Register a new user account with email and password. Returns user information and sets JWT authentication cookies.

**Request**:

Headers:
```
Content-Type: application/json
```

Body (JSON):
```json
{
  "email": "student@example.com",
  "password": "SecurePass123!"
}
```

**Request Validation**:
- `email`: Required, valid email format, unique across system
- `password`: Required, minimum 8 characters, at least one uppercase letter, at least one number, at least one special character

**Response** (201 Created):

Headers:
```
Set-Cookie: access_token=<jwt>; HttpOnly; Secure; SameSite=Strict; Path=/
Set-Cookie: refresh_token=<jwt>; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=604800
Content-Type: application/json
```

Body (JSON):
```json
{
  "id": "user_123abc",
  "email": "student@example.com",
  "created_at": "2025-12-16T14:30:00Z",
  "message": "Account created successfully"
}
```

**Error Responses**:

400 Bad Request (Validation Error):
```json
{
  "detail": "Email must be in valid format (example@domain.com)"
}
```

400 Bad Request (Weak Password):
```json
{
  "detail": "Password must contain at least 8 characters, including uppercase, lowercase, number, and special character"
}
```

409 Conflict (Email Exists):
```json
{
  "detail": "Email already registered. Please log in or use password recovery."
}
```

500 Internal Server Error:
```json
{
  "detail": "Account creation failed. Please try again."
}
```

---

## Endpoint: POST `/api/v1/auth/login`

**Description**: Authenticate user with email and password. Returns user information and sets JWT authentication cookies.

**Request**:

Headers:
```
Content-Type: application/json
```

Body (JSON):
```json
{
  "email": "student@example.com",
  "password": "SecurePass123!"
}
```

**Request Validation**:
- `email`: Required, valid email format
- `password`: Required, non-empty string

**Response** (200 OK):

Headers:
```
Set-Cookie: access_token=<jwt>; HttpOnly; Secure; SameSite=Strict; Path=/
Set-Cookie: refresh_token=<jwt>; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=604800
Content-Type: application/json
```

Body (JSON):
```json
{
  "id": "user_123abc",
  "email": "student@example.com",
  "created_at": "2025-12-16T14:30:00Z",
  "message": "Login successful"
}
```

**Error Responses**:

400 Bad Request:
```json
{
  "detail": "Email and password are required"
}
```

401 Unauthorized (Invalid Credentials):
```json
{
  "detail": "Invalid email or password"
}
```

404 Not Found (User Not Registered):
```json
{
  "detail": "Email not found. Please register first or check email spelling."
}
```

429 Too Many Requests (Rate Limited):
```json
{
  "detail": "Too many login attempts. Please try again in 15 minutes."
}
```

500 Internal Server Error:
```json
{
  "detail": "Login failed. Please try again."
}
```

---

## Endpoint: POST `/api/v1/auth/logout`

**Description**: Terminate user session and clear authentication cookies. Subsequent requests without valid token will be rejected.

**Request**:

Headers:
```
Authorization: Bearer <access_token>
```

(or token automatically sent via HTTP-only cookie)

Body: Empty (no request body required)

**Response** (200 OK):

Headers:
```
Set-Cookie: access_token=; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=0
Set-Cookie: refresh_token=; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=0
Content-Type: application/json
```

Body (JSON):
```json
{
  "message": "Logout successful"
}
```

**Error Responses**:

401 Unauthorized (Not Authenticated):
```json
{
  "detail": "Not authenticated. Please log in first."
}
```

500 Internal Server Error:
```json
{
  "detail": "Logout failed. Please try again."
}
```

---

## Endpoint: POST `/api/v1/auth/refresh`

**Description**: Refresh access token using valid refresh token. Returns new access token that replaces the expired one.

**Request**:

Headers:
```
Content-Type: application/json
```

(Refresh token automatically sent via HTTP-only cookie, or explicitly included in body)

Body (JSON - optional if using cookie):
```json
{
  "refresh_token": "<refresh_token_value>"
}
```

**Response** (200 OK):

Headers:
```
Set-Cookie: access_token=<new_jwt>; HttpOnly; Secure; SameSite=Strict; Path=/
Content-Type: application/json
```

Body (JSON):
```json
{
  "access_token": "<new_jwt>",
  "expires_in": 900,
  "message": "Token refreshed successfully"
}
```

Where:
- `access_token`: New JWT token valid for 15 minutes
- `expires_in`: Token lifetime in seconds

**Error Responses**:

401 Unauthorized (Invalid or Expired Refresh Token):
```json
{
  "detail": "Refresh token expired or invalid. Please log in again."
}
```

401 Unauthorized (Token Tampered):
```json
{
  "detail": "Invalid token signature. Please log in again."
}
```

403 Forbidden (Refresh Token Revoked):
```json
{
  "detail": "Refresh token revoked. Please log in again."
}
```

500 Internal Server Error:
```json
{
  "detail": "Token refresh failed. Please try again."
}
```

---

## JWT Token Structure

### Access Token (15 minutes validity)
```json
{
  "sub": "user_123abc",
  "email": "student@example.com",
  "iat": 1702748400,
  "exp": 1702749300,
  "type": "access"
}
```

### Refresh Token (7 days validity)
```json
{
  "sub": "user_123abc",
  "email": "student@example.com",
  "iat": 1702748400,
  "exp": 1703353200,
  "type": "refresh"
}
```

---

## Security Requirements

### Cookie Configuration
- **HttpOnly**: Cannot be accessed via JavaScript (prevents XSS theft)
- **Secure**: Transmitted only over HTTPS in production
- **SameSite=Strict**: Prevents CSRF attacks
- **Path=/**: Available to entire application

### Token Validation
- Access token must be validated on every protected endpoint
- Refresh token must be validated server-side and revocable
- Token expiration times must be enforced strictly
- Invalid or tampered tokens must be rejected with 401 Unauthorized

### Password Security
- Passwords must be hashed with bcrypt (salt rounds: 12) or Argon2
- Passwords never logged or transmitted in plaintext
- Password requirements enforced at registration and login

### Rate Limiting
- Login attempts: Max 5 failures per 15 minutes per IP address
- Registration: Max 10 new accounts per hour per IP address
- Token refresh: Max 100 requests per hour per user

---

## Session Management

### Session Duration
- **Access Token**: 15 minutes (short-lived for security)
- **Refresh Token**: 7 days (allows persistent sessions)
- **Session Cookie**: HttpOnly, expires with refresh token

### Concurrent Sessions
- Multiple concurrent sessions per user allowed (different devices)
- Each session has independent token pair
- Logout clears only current session, not all user sessions
- (Future: Add device management to revoke specific sessions)

### Token Refresh Flow
1. Client detects access token near expiration (< 2 minutes remaining)
2. Client sends refresh token to `/api/v1/auth/refresh`
3. Backend validates refresh token and issues new access token
4. Client stores new access token in HTTP-only cookie
5. If refresh token expired (>7 days), user must re-authenticate via login

---

## CORS Configuration

**Development** (localhost:3000):
```
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Allow-Credentials: true
Access-Control-Allow-Methods: GET, POST, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization
```

**Production**:
```
Access-Control-Allow-Origin: https://studyflow.example.com
Access-Control-Allow-Credentials: true
Access-Control-Allow-Methods: GET, POST, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization
```

---

## Implementation Notes

### Backend (FastAPI)
- Use `python-jose` for JWT token generation and validation
- Use `passlib[bcrypt]` for password hashing
- Use `Better Auth` library for session management
- Implement rate limiting via dependency injection (e.g., `slowapi` library)
- Set `secure=True` for cookies only in production HTTPS environments

### Frontend (Next.js)
- Use `Better Auth` client library to automatically manage token cookies
- Configure `axios` to include credentials in all requests: `axios.defaults.withCredentials = true`
- Listen for token expiration events and automatically refresh
- Redirect to login page on 401 Unauthorized
- Clear cookies on logout

### Testing
- Mock JWT token generation/validation for unit tests
- Test token expiration handling and refresh flow
- Test rate limiting with multiple rapid requests
- Test cookie security attributes (HttpOnly, Secure, SameSite)
- Test CORS headers for both development and production origins
