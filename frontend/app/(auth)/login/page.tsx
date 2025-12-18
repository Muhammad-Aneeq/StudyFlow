// File: frontend/app/(auth)/login/page.tsx
// Description: User login page with email/password form and redirect support

'use client'

import * as React from 'react'
import Link from 'next/link'
import { useRouter, useSearchParams } from 'next/navigation'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useAuthStore } from '@/lib/stores/auth-store'
import { loginSchema, type LoginFormData } from '@/lib/validation/auth-validation'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { PasswordInput } from '@/components/auth/password-input'
import { ErrorMessage } from '@/components/auth/error-message'

export default function LoginPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const login = useAuthStore((state) => state.login)
  const isLoading = useAuthStore((state) => state.isLoading)
  const [error, setError] = React.useState<string | null>(null)

  // Get redirect URL from query params if user was redirected from a protected route
  const redirectUrl = searchParams.get('redirect') || '/dashboard'

  const {
    register: registerField,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    mode: 'onBlur',
  })

  const onSubmit = async (data: LoginFormData) => {
    try {
      setError(null)
      await login(data)
      // On success, redirect to the intended page or dashboard
      router.push(redirectUrl)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed. Please check your credentials and try again.')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 px-4 py-8 md:p-4">
      <Card className="w-full max-w-md">
        <CardHeader className="space-y-1 px-4 py-6 md:px-6 md:py-6">
          <CardTitle className="text-xl md:text-2xl font-bold text-center">Welcome back</CardTitle>
          <CardDescription className="text-sm md:text-base text-center">
            Sign in to your StudyFlow account to continue
          </CardDescription>
        </CardHeader>

        <form onSubmit={handleSubmit(onSubmit)}>
          <CardContent className="space-y-4 px-4 md:px-6">
            {/* Global error message */}
            <ErrorMessage message={error} />

            {/* Redirect notice if user was sent from a protected route */}
            {searchParams.get('redirect') && (
              <div className="bg-blue-50 border border-blue-200 rounded-md p-3 text-sm text-blue-800">
                Please sign in to continue to your requested page.
              </div>
            )}

            {/* Email field */}
            <div className="space-y-2">
              <Label htmlFor="email" className="text-sm md:text-base">Email</Label>
              <Input
                id="email"
                type="email"
                placeholder="student@university.edu"
                autoComplete="email"
                autoFocus
                disabled={isLoading}
                className="h-11 md:h-10 text-base md:text-sm"
                {...registerField('email')}
                aria-invalid={!!errors.email}
                aria-describedby={errors.email ? 'email-error' : undefined}
              />
              {errors.email && (
                <p id="email-error" className="text-sm text-destructive" role="alert">
                  {errors.email.message}
                </p>
              )}
            </div>

            {/* Password field */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label htmlFor="password" className="text-sm md:text-base">Password</Label>
                <Link
                  href="/reset-password"
                  className="text-xs md:text-sm text-primary hover:underline min-h-touch flex items-center"
                  tabIndex={-1}
                >
                  Forgot password?
                </Link>
              </div>
              <PasswordInput
                id="password"
                placeholder="Enter your password"
                autoComplete="current-password"
                disabled={isLoading}
                className="h-11 md:h-10 text-base md:text-sm"
                {...registerField('password')}
                aria-invalid={!!errors.password}
                aria-describedby={errors.password ? 'password-error' : undefined}
              />
              {errors.password && (
                <p id="password-error" className="text-sm text-destructive" role="alert">
                  {errors.password.message}
                </p>
              )}
            </div>
          </CardContent>

          <CardFooter className="flex flex-col space-y-4 px-4 pb-6 md:px-6 md:pb-6">
            <Button
              type="submit"
              className="w-full min-h-touch md:min-h-0 text-base md:text-sm"
              disabled={isLoading}
            >
              {isLoading ? 'Signing in...' : 'Sign in'}
            </Button>

            <p className="text-sm text-center text-muted-foreground">
              Don't have an account?{' '}
              <Link href="/register" className="text-primary hover:underline font-medium">
                Create account
              </Link>
            </p>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}
