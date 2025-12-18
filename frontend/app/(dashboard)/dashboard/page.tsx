// File: frontend/app/(dashboard)/page.tsx
// Description: Dashboard home page with welcome message and overview

'use client'

import * as React from 'react'
import { useUser } from '@/lib/stores/auth-store'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import Link from 'next/link'
import { CheckSquare, BookOpen, BarChart3, Target, Clock, TrendingUp } from 'lucide-react'
import { StrategistInsights, TimekeeperSchedule } from '@/components/ai'
import { ActivityStream } from '@/components/activity'

export default function DashboardPage() {
  const user = useUser()
  const [mounted, setMounted] = React.useState(false)

  // Handle hydration - only render after client-side mount
  React.useEffect(() => {
    setMounted(true)
  }, [])

  // Get greeting based on time of day
  const getGreeting = () => {
    const hour = new Date().getHours()
    if (hour < 12) return 'Good morning'
    if (hour < 18) return 'Good afternoon'
    return 'Good evening'
  }

  // Show loading state during hydration
  if (!mounted) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Welcome section */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">
          {getGreeting()}, {user?.email?.split('@')[0] || 'Student'}!
        </h1>
        <p className="text-gray-600 mt-2">
          Welcome to your StudyFlow dashboard. Here&apos;s what you need to focus on today.
        </p>
      </div>

      {/* Quick stats grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* Tasks card */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Tasks</CardTitle>
            <CheckSquare className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">0</div>
            <p className="text-xs text-muted-foreground mt-1">No tasks yet</p>
            <Button asChild variant="link" className="mt-2 p-0 h-auto">
              <Link href="/dashboard/tasks">View all tasks</Link>
            </Button>
          </CardContent>
        </Card>

        {/* Courses card */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Courses</CardTitle>
            <BookOpen className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">0</div>
            <p className="text-xs text-muted-foreground mt-1">No courses enrolled</p>
            <Button asChild variant="link" className="mt-2 p-0 h-auto">
              <Link href="/dashboard/courses">Browse courses</Link>
            </Button>
          </CardContent>
        </Card>

        {/* Progress card */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Weekly Progress</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">0%</div>
            <p className="text-xs text-muted-foreground mt-1">Start tracking your progress</p>
            <Button asChild variant="link" className="mt-2 p-0 h-auto">
              <Link href="/dashboard/analytics">View analytics</Link>
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* AI Insights Section */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        <div className="lg:col-span-1">
          <StrategistInsights />
        </div>
        <div className="lg:col-span-2">
          <TimekeeperSchedule />
        </div>
        <div className="lg:col-span-1">
          <ActivityStream refreshInterval={30000} maxEntries={50} days={30} />
        </div>
      </div>

      {/* Getting Started and AI Features Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Getting started card */}
        <Card>
          <CardHeader>
            <CardTitle>Get Started with StudyFlow</CardTitle>
            <CardDescription>
              Follow these steps to make the most of your study experience
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 font-semibold text-sm">
                1
              </div>
              <div className="flex-1">
                <h4 className="font-medium text-sm">Add your first task</h4>
                <p className="text-sm text-muted-foreground">
                  Create tasks to organize your study schedule
                </p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 font-semibold text-sm">
                2
              </div>
              <div className="flex-1">
                <h4 className="font-medium text-sm">Enroll in courses</h4>
                <p className="text-sm text-muted-foreground">
                  Track your courses and assignments in one place
                </p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 font-semibold text-sm">
                3
              </div>
              <div className="flex-1">
                <h4 className="font-medium text-sm">Monitor your progress</h4>
                <p className="text-sm text-muted-foreground">
                  View analytics to stay on track with your goals
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* AI features card */}
        <Card>
            <CardHeader>
              <CardTitle>AI-Powered Study Tools</CardTitle>
              <CardDescription>
                Let StudyFlow&apos;s AI agents help you study smarter
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center space-x-3 p-3 rounded-lg bg-gradient-to-r from-purple-50 to-pink-50">
                <Target className="h-5 w-5 text-purple-600" />
                <div>
                  <h4 className="font-medium text-sm">Smart Task Prioritization</h4>
                  <p className="text-xs text-muted-foreground">
                    AI suggests which tasks to focus on first
                  </p>
                </div>
              </div>
              <div className="flex items-center space-x-3 p-3 rounded-lg bg-gradient-to-r from-blue-50 to-indigo-50">
                <Clock className="h-5 w-5 text-blue-600" />
                <div>
                  <h4 className="font-medium text-sm">Schedule Optimization</h4>
                  <p className="text-xs text-muted-foreground">
                    Get personalized study schedule recommendations
                  </p>
                </div>
              </div>
              <div className="flex items-center space-x-3 p-3 rounded-lg bg-gradient-to-r from-green-50 to-emerald-50">
                <BarChart3 className="h-5 w-5 text-green-600" />
                <div>
                  <h4 className="font-medium text-sm">Progress Tracking</h4>
                  <p className="text-xs text-muted-foreground">
                    Monitor your learning progress with AI insights
                  </p>
                </div>
              </div>
            </CardContent>
        </Card>
      </div>

      {/* Account info */}
      <Card>
        <CardHeader>
          <CardTitle>Account Information</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-muted-foreground">Email:</span>
            <span className="font-medium">{user?.email}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-muted-foreground">Account Status:</span>
            <span className="font-medium text-green-600">Active</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-muted-foreground">Member Since:</span>
            <span className="font-medium">
              {user?.created_at
                ? new Date(user.created_at).toLocaleDateString('en-US', {
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric',
                  })
                : 'N/A'}
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
