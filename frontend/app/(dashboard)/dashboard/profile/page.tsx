// File: frontend/app/(dashboard)/profile/page.tsx
// Description: User profile page with account information and logout functionality

'use client'

import * as React from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore, useUser } from '@/lib/stores/auth-store'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { LogOut, User, Mail, Calendar, Shield, AlertCircle } from 'lucide-react'
import { ErrorMessage } from '@/components/auth/error-message'

export default function ProfilePage() {
  const router = useRouter()
  const user = useUser()
  const logout = useAuthStore((state) => state.logout)
  const isLoading = useAuthStore((state) => state.isLoading)
  const [error, setError] = React.useState<string | null>(null)
  const [showLogoutConfirm, setShowLogoutConfirm] = React.useState(false)

  const handleLogout = async () => {
    try {
      setError(null)
      await logout()
      // Redirect to login page after successful logout
      router.push('/login')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Logout failed. Please try again.')
    }
  }

  if (!user) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <p className="text-muted-foreground">Loading user information...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Page header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Profile Settings</h1>
        <p className="text-gray-600 mt-2">
          Manage your account information and preferences
        </p>
      </div>

      {/* Error message */}
      <ErrorMessage message={error} />

      {/* Profile information card */}
      <Card>
        <CardHeader>
          <div className="flex items-center space-x-4">
            <div className="h-16 w-16 rounded-full bg-gradient-to-br from-purple-400 to-pink-400 flex items-center justify-center">
              <User className="h-8 w-8 text-white" />
            </div>
            <div>
              <CardTitle>Account Information</CardTitle>
              <CardDescription>Your personal details and account status</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Email */}
          <div className="space-y-2">
            <Label className="flex items-center space-x-2 text-sm font-medium">
              <Mail className="h-4 w-4 text-muted-foreground" />
              <span>Email Address</span>
            </Label>
            <p className="text-base text-gray-900 pl-6">{user.email}</p>
          </div>

          {/* User ID */}
          <div className="space-y-2">
            <Label className="flex items-center space-x-2 text-sm font-medium">
              <Shield className="h-4 w-4 text-muted-foreground" />
              <span>User ID</span>
            </Label>
            <p className="text-sm text-gray-600 font-mono pl-6">{user.id}</p>
          </div>

          {/* Account status */}
          <div className="space-y-2">
            <Label className="flex items-center space-x-2 text-sm font-medium">
              <AlertCircle className="h-4 w-4 text-muted-foreground" />
              <span>Account Status</span>
            </Label>
            <div className="pl-6">
              <span
                className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                  user.is_active
                    ? 'bg-green-100 text-green-800'
                    : 'bg-red-100 text-red-800'
                }`}
              >
                {user.is_active ? 'Active' : 'Inactive'}
              </span>
            </div>
          </div>

          {/* Member since */}
          <div className="space-y-2">
            <Label className="flex items-center space-x-2 text-sm font-medium">
              <Calendar className="h-4 w-4 text-muted-foreground" />
              <span>Member Since</span>
            </Label>
            <p className="text-base text-gray-900 pl-6">
              {new Date(user.created_at).toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'long',
                day: 'numeric',
              })}
            </p>
          </div>

          {/* Last updated */}
          <div className="space-y-2">
            <Label className="flex items-center space-x-2 text-sm font-medium">
              <Calendar className="h-4 w-4 text-muted-foreground" />
              <span>Last Updated</span>
            </Label>
            <p className="text-base text-gray-900 pl-6">
              {new Date(user.updated_at).toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'long',
                day: 'numeric',
              })}
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Security section */}
      <Card>
        <CardHeader>
          <CardTitle>Security</CardTitle>
          <CardDescription>Manage your account security and sessions</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
            <div>
              <h4 className="font-medium">Password</h4>
              <p className="text-sm text-muted-foreground">
                Last changed: {new Date(user.updated_at).toLocaleDateString()}
              </p>
            </div>
            <Button variant="outline" disabled>
              Change Password
              <span className="ml-2 text-xs text-muted-foreground">(Coming soon)</span>
            </Button>
          </div>

          <div className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
            <div>
              <h4 className="font-medium">Email Verification</h4>
              <p className="text-sm text-muted-foreground">
                Status: {user.is_verified ? 'Verified' : 'Not verified'}
              </p>
            </div>
            {!user.is_verified && (
              <Button variant="outline" disabled>
                Verify Email
                <span className="ml-2 text-xs text-muted-foreground">(Coming soon)</span>
              </Button>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Logout section */}
      <Card className="border-red-200">
        <CardHeader>
          <CardTitle className="text-red-700">Sign Out</CardTitle>
          <CardDescription>
            Sign out of your account on this device
          </CardDescription>
        </CardHeader>
        <CardContent>
          {!showLogoutConfirm ? (
            <Button
              variant="destructive"
              onClick={() => setShowLogoutConfirm(true)}
              disabled={isLoading}
              className="w-full sm:w-auto"
            >
              <LogOut className="mr-2 h-4 w-4" />
              Sign Out
            </Button>
          ) : (
            <div className="space-y-4">
              <div className="bg-yellow-50 border border-yellow-200 rounded-md p-4">
                <p className="text-sm text-yellow-800">
                  Are you sure you want to sign out? You'll need to sign in again to access your account.
                </p>
              </div>
              <div className="flex space-x-3">
                <Button
                  variant="destructive"
                  onClick={handleLogout}
                  disabled={isLoading}
                >
                  {isLoading ? 'Signing out...' : 'Yes, Sign Out'}
                </Button>
                <Button
                  variant="outline"
                  onClick={() => setShowLogoutConfirm(false)}
                  disabled={isLoading}
                >
                  Cancel
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
