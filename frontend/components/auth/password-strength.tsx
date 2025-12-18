// File: frontend/components/auth/password-strength.tsx
// Description: Password strength indicator component with visual feedback

'use client'

import * as React from 'react'
import { calculatePasswordStrength } from '@/lib/validation/auth-validation'
import { cn } from '@/lib/utils'

interface PasswordStrengthProps {
  password: string
  className?: string
}

export function PasswordStrength({ password, className }: PasswordStrengthProps) {
  // Don't show indicator if password is empty
  if (!password) {
    return null
  }

  const { score, label, color } = calculatePasswordStrength(password)
  const maxScore = 6
  const percentage = (score / maxScore) * 100

  // Map color names to Tailwind classes
  const colorClasses = {
    destructive: 'bg-red-500',
    warning: 'bg-yellow-500',
    success: 'bg-green-500',
  }

  return (
    <div className={cn('space-y-2', className)}>
      {/* Progress bar */}
      <div className="h-2 w-full rounded-full bg-secondary overflow-hidden">
        <div
          className={cn(
            'h-full transition-all duration-300 ease-in-out',
            colorClasses[color as keyof typeof colorClasses]
          )}
          style={{ width: `${percentage}%` }}
          role="progressbar"
          aria-valuenow={score}
          aria-valuemin={0}
          aria-valuemax={maxScore}
          aria-label="Password strength"
        />
      </div>

      {/* Label */}
      <p className="text-sm text-muted-foreground">
        Password strength: <span className="font-medium">{label}</span>
      </p>

      {/* Requirements checklist */}
      <ul className="text-xs text-muted-foreground space-y-1">
        <li className={password.length >= 8 ? 'text-green-600' : ''}>
          {password.length >= 8 ? '✓' : '○'} At least 8 characters
        </li>
        <li className={/[A-Z]/.test(password) ? 'text-green-600' : ''}>
          {/[A-Z]/.test(password) ? '✓' : '○'} One uppercase letter
        </li>
        <li className={/[a-z]/.test(password) ? 'text-green-600' : ''}>
          {/[a-z]/.test(password) ? '✓' : '○'} One lowercase letter
        </li>
        <li className={/[0-9]/.test(password) ? 'text-green-600' : ''}>
          {/[0-9]/.test(password) ? '✓' : '○'} One number
        </li>
        <li className={/[^A-Za-z0-9]/.test(password) ? 'text-green-600' : ''}>
          {/[^A-Za-z0-9]/.test(password) ? '✓' : '○'} One special character
        </li>
      </ul>
    </div>
  )
}
