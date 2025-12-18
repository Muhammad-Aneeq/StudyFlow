// File: frontend/middleware.ts
// Description: Next.js middleware for authentication and protected route management with token refresh

import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

// Define public routes that don't require authentication
const publicRoutes = ['/', '/login', '/register', '/reset-password']

// Define auth routes that should redirect to dashboard if authenticated
const authRoutes = ['/login', '/register', '/reset-password']

// Define protected routes that require authentication
const protectedRoutes = ['/dashboard']

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl

  // Check if the current path is a protected route
  const isProtectedRoute = protectedRoutes.some((route) => pathname.startsWith(route))
  const isAuthRoute = authRoutes.includes(pathname)

  // Get authentication token from cookies
  const accessToken = request.cookies.get('access_token')?.value
  const refreshToken = request.cookies.get('refresh_token')?.value

  // User is authenticated if they have a valid access token cookie
  // Note: The auth-storage from Zustand is in localStorage, not cookies
  const isAuthenticated = !!accessToken

  // Redirect to login if accessing protected route without authentication
  if (isProtectedRoute && !isAuthenticated) {
    const loginUrl = new URL('/login', request.url)
    loginUrl.searchParams.set('redirect', pathname)
    return NextResponse.redirect(loginUrl)
  }

  // Redirect to dashboard if accessing auth routes while authenticated
  if (isAuthenticated && isAuthRoute) {
    return NextResponse.redirect(new URL('/dashboard', request.url))
  }

  // Token refresh logic: If we have a refresh token but no access token,
  // attempt to refresh on protected routes
  // Note: This is a simplified approach. In production, you'd typically
  // handle token refresh in the API client interceptor or a dedicated endpoint.
  if (isProtectedRoute && !accessToken && refreshToken) {
    try {
      // Make a request to refresh the token
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${apiUrl}/api/v1/auth/refresh`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Cookie: `refresh_token=${refreshToken}`,
        },
        credentials: 'include',
      })

      if (response.ok) {
        // Token refreshed successfully, continue with the request
        const nextResponse = NextResponse.next()

        // Copy any Set-Cookie headers from the refresh response
        const setCookieHeaders = response.headers.get('set-cookie')
        if (setCookieHeaders) {
          nextResponse.headers.set('set-cookie', setCookieHeaders)
        }

        return nextResponse
      } else {
        // Refresh failed, redirect to login
        const loginUrl = new URL('/login', request.url)
        loginUrl.searchParams.set('redirect', pathname)
        loginUrl.searchParams.set('session_expired', 'true')
        return NextResponse.redirect(loginUrl)
      }
    } catch (error) {
      // Refresh attempt failed, redirect to login
      const loginUrl = new URL('/login', request.url)
      loginUrl.searchParams.set('redirect', pathname)
      return NextResponse.redirect(loginUrl)
    }
  }

  return NextResponse.next()
}

// Configure which routes the middleware should run on
export const config = {
  matcher: [
    /*
     * Match all request paths except:
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     * - public folder
     * - api routes (handled separately)
     */
    '/((?!_next/static|_next/image|favicon.ico|.*\\.(?:svg|png|jpg|jpeg|gif|webp)$).*)',
  ],
}
