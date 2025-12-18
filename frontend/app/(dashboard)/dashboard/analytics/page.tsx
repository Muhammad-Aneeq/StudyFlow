// File: frontend/app/(dashboard)/dashboard/analytics/page.tsx
// Description: Analytics page showing user statistics and progress visualization

'use client'

import { BarChart3, TrendingUp, Clock, CheckCircle2 } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function AnalyticsPage() {
  return (
    <div className="space-y-4 md:space-y-6">
      {/* Page Header */}
      <div className="flex flex-col gap-3 md:gap-4">
        <div className="min-w-0 flex-1">
          <h1 className="text-2xl md:text-3xl font-bold tracking-tight">Analytics</h1>
          <p className="text-sm md:text-base text-muted-foreground mt-1">
            Track your progress and study patterns
          </p>
        </div>
      </div>

      {/* Coming Soon Notice */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            Coming Soon
          </CardTitle>
          <CardDescription>
            Analytics dashboard is currently under development
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <p className="text-sm text-muted-foreground">
              The analytics page will provide insights into your study habits and progress, including:
            </p>

            <div className="grid gap-3 md:gap-4 sm:grid-cols-2">
              <div className="flex items-start gap-3 p-3 rounded-lg border bg-card">
                <TrendingUp className="h-5 w-5 text-primary mt-0.5" />
                <div>
                  <h4 className="font-medium text-sm">Progress Trends</h4>
                  <p className="text-xs text-muted-foreground mt-1">
                    Track completion rates and productivity over time
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3 p-3 rounded-lg border bg-card">
                <Clock className="h-5 w-5 text-primary mt-0.5" />
                <div>
                  <h4 className="font-medium text-sm">Time Analytics</h4>
                  <p className="text-xs text-muted-foreground mt-1">
                    Analyze study time patterns and efficiency
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3 p-3 rounded-lg border bg-card">
                <CheckCircle2 className="h-5 w-5 text-primary mt-0.5" />
                <div>
                  <h4 className="font-medium text-sm">Task Completion</h4>
                  <p className="text-xs text-muted-foreground mt-1">
                    View completion statistics by course and priority
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3 p-3 rounded-lg border bg-card">
                <BarChart3 className="h-5 w-5 text-primary mt-0.5" />
                <div>
                  <h4 className="font-medium text-sm">Performance Insights</h4>
                  <p className="text-xs text-muted-foreground mt-1">
                    AI-powered recommendations based on your data
                  </p>
                </div>
              </div>
            </div>

            <div className="mt-6 p-4 rounded-lg bg-muted/50 border border-muted">
              <p className="text-sm text-muted-foreground">
                <strong className="text-foreground">Note:</strong> In the meantime, you can view task statistics on the{' '}
                <a href="/dashboard/tasks" className="text-primary hover:underline">Tasks page</a>
                {' '}and{' '}
                <a href="/dashboard" className="text-primary hover:underline">Dashboard</a>.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
