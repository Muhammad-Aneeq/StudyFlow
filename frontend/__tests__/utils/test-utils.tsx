// File: frontend/__tests__/utils/test-utils.tsx
// Description: Custom render function and utilities for testing React components with providers

import React, { ReactElement } from 'react'
import { render, RenderOptions } from '@testing-library/react'

/**
 * AllProviders component wraps children with all necessary providers
 * (auth store, router, etc.)
 */
interface AllProvidersProps {
  children: React.ReactNode
}

function AllProviders({ children }: AllProvidersProps) {
  // TODO: Add providers as they are implemented
  // Example providers to add later:
  // - Auth store provider (if using React Context)
  // - Theme provider
  // - Query client provider (if using React Query)

  return <>{children}</>
}

/**
 * Custom render function that wraps components with providers
 *
 * Usage:
 * ```tsx
 * import { renderWithProviders } from '@/__tests__/utils/test-utils'
 *
 * test('my test', () => {
 *   renderWithProviders(<MyComponent />)
 *   // assertions...
 * })
 * ```
 */
export function renderWithProviders(
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>
) {
  return render(ui, { wrapper: AllProviders, ...options })
}

/**
 * Mock user data for testing
 */
export const mockUser = {
  id: 'test-user-id',
  email: 'test@example.com',
  is_active: true,
  is_verified: true,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
}

/**
 * Mock auth state helper
 */
export const mockAuthState = {
  authenticated: {
    user: mockUser,
    isAuthenticated: true,
    isLoading: false,
  },
  unauthenticated: {
    user: null,
    isAuthenticated: false,
    isLoading: false,
  },
  loading: {
    user: null,
    isAuthenticated: false,
    isLoading: true,
  },
}

/**
 * Mock Next.js router
 */
export const mockRouter = {
  push: jest.fn(),
  replace: jest.fn(),
  prefetch: jest.fn(),
  back: jest.fn(),
  pathname: '/',
  query: {},
  asPath: '/',
}

/**
 * Helper to wait for async operations
 */
export const waitForAsync = () => new Promise((resolve) => setTimeout(resolve, 0))

/**
 * Mock API response helper
 */
export const mockApiResponse = <T,>(data: T, status = 200) => ({
  data,
  status,
  statusText: 'OK',
  headers: {},
  config: {} as any,
})

/**
 * Mock API error helper
 */
export const mockApiError = (message: string, status = 400) => ({
  response: {
    data: { message },
    status,
    statusText: 'Bad Request',
    headers: {},
    config: {} as any,
  },
  isAxiosError: true,
  message,
})

// Re-export everything from React Testing Library
export * from '@testing-library/react'
export { default as userEvent } from '@testing-library/user-event'
