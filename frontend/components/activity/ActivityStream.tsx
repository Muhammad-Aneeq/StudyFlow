// File: frontend/components/activity/ActivityStream.tsx
'use client'

import * as React from 'react'
import { useState, useEffect, useMemo, useCallback } from 'react'
import {
  Activity,
  RefreshCw,
  AlertCircle,
  Sparkles,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'
import {
  startOfDay,
  subDays,
  isThisWeek,
  isSameDay,
  format,
} from 'date-fns'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { ActivityEntry } from './ActivityEntry'
import { getActivityStream } from '@/lib/api/activity'
import type {
  ActivityEntry as ActivityEntryType,
  GroupedActivities,
  ActivityFilters,
  DateGroupLabel,
} from '@/types/activity'

function getDateLabel(date: Date): DateGroupLabel {
  const today = startOfDay(new Date())
  const entryDate = startOfDay(date)

  if (isSameDay(entryDate, today)) return 'Today'
  if (isSameDay(entryDate, subDays(today, 1))) return 'Yesterday'
  if (isThisWeek(entryDate, { weekStartsOn: 0 }) && entryDate < today) return 'This Week'

  const lastWeekStart = subDays(today, 14)
  const lastWeekEnd = subDays(today, 7)
  if (entryDate >= lastWeekStart && entryDate < lastWeekEnd) return 'Last Week'

  return format(entryDate, 'MMMM d, yyyy')
}

function groupEntriesByDate(entries: ActivityEntryType[]): GroupedActivities[] {
  const groups = new Map<DateGroupLabel, ActivityEntryType[]>()

  entries.forEach((entry) => {
    const date = new Date(entry.created_at)
    const label = getDateLabel(date)
    if (!groups.has(label)) groups.set(label, [])
    groups.get(label)!.push(entry)
  })

  const groupOrder: DateGroupLabel[] = ['Today', 'Yesterday', 'This Week', 'Last Week']
  const result: GroupedActivities[] = []

  groupOrder.forEach((label) => {
    if (groups.has(label)) {
      result.push({ label, entries: groups.get(label)! })
      groups.delete(label)
    }
  })

  const remaining = Array.from(groups.entries())
    .map(([label, entries]) => ({
      label,
      entries,
      date: new Date(entries[0].created_at),
    }))
    .sort((a, b) => b.date.getTime() - a.date.getTime())

  remaining.forEach(({ label, entries }) => result.push({ label, entries }))

  return result
}

interface ActivityStreamProps {
  refreshInterval?: number
  maxEntries?: number
  days?: number
  className?: string
}

export function ActivityStream({
  refreshInterval = 30000,
  maxEntries = 50,
  days = 30,
  className,
}: ActivityStreamProps) {
  const [entries, setEntries] = useState<ActivityEntryType[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [lastFetchTime, setLastFetchTime] = useState<Date | null>(null)
  const [isExpanded, setIsExpanded] = useState(true)

  const fetchActivityStream = useCallback(
    async (showLoadingState = true) => {
      if (showLoadingState) {
        setIsLoading(true)
      } else {
        setIsRefreshing(true)
      }
      setError(null)

      try {
        const filters: ActivityFilters = {
          days,
          limit: maxEntries,
          offset: 0,
        }

        const response = await getActivityStream(filters)
        setEntries(response.entries || [])
        setLastFetchTime(new Date())
      } catch (err: any) {
        console.error('Failed to fetch activity stream:', err)

        let errorMessage = 'Failed to load activity stream'

        if (err?.response?.status === 401 || err?.message?.includes('authenticated')) {
          errorMessage = 'Please log in to view your activity stream'
          setEntries([]) // Clear any stale data
        } else {
          errorMessage = err instanceof Error ? err.message : errorMessage
        }

        setError(errorMessage)
      } finally {
        setIsLoading(false)
        setIsRefreshing(false)
      }
    },
    [days, maxEntries]
  )

  // Initial load
  useEffect(() => {
    fetchActivityStream(true)
  }, [fetchActivityStream])

  // Auto-refresh polling
  useEffect(() => {
    if (refreshInterval <= 0 || error?.includes('log in')) return

    const interval = setInterval(() => {
      fetchActivityStream(false)
    }, refreshInterval)

    return () => clearInterval(interval)
  }, [refreshInterval, fetchActivityStream, error])

  const handleRefresh = () => {
    fetchActivityStream(false)
  }

  const groupedEntries = useMemo(() => groupEntriesByDate(entries), [entries])
  const hasEntries = entries.length > 0

  // Loading skeleton
  if (isLoading && !isRefreshing) {
    return (
      <Card className={className}>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Activity className="h-5 w-5 text-blue-600" />
            <CardTitle className="text-lg">Activity Stream</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col items-center justify-center py-12">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
            <p className="mt-4 text-sm text-muted-foreground">Loading activity...</p>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className={className}>
      <CardHeader>
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-2 flex-1 min-w-0">
            <Activity className="h-5 w-5 text-blue-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1 min-w-0">
              <CardTitle className="text-lg">Activity Stream</CardTitle>
              <CardDescription className="mt-1">
                Recent activity and AI agent updates
              </CardDescription>
            </div>
          </div>

          <div className="flex items-center gap-2 flex-shrink-0">
            {refreshInterval > 0 && !error?.includes('log in') && (
              <Badge variant="outline" className="text-xs">
                <span className="mr-1.5 h-2 w-2 rounded-full bg-green-500 animate-pulse"></span>
                Live
              </Badge>
            )}

            <Button
              variant="ghost"
              size="sm"
              onClick={handleRefresh}
              disabled={isRefreshing}
              className="h-8 w-8 p-0"
            >
              <RefreshCw className={`h-4 w-4 ${isRefreshing ? 'animate-spin' : ''}`} />
              <span className="sr-only">Refresh activity</span>
            </Button>

            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsExpanded(!isExpanded)}
              className="h-8 w-8 p-0"
            >
              {isExpanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              <span className="sr-only">
                {isExpanded ? 'Collapse' : 'Expand'} activity stream
              </span>
            </Button>
          </div>
        </div>

        {lastFetchTime && !error && (
          <p className="text-xs text-muted-foreground mt-2">
            Updated {format(lastFetchTime, 'h:mm:ss a')}
          </p>
        )}
      </CardHeader>

      {isExpanded && (
        <CardContent>
          {/* Authentication / Error Message */}
          {error && (
            <div className="rounded-md bg-destructive/10 p-4 mb-6 text-sm text-destructive flex items-start gap-3">
              <AlertCircle className="h-5 w-5 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium">Unable to load activity</p>
                <p className="mt-1">{error}</p>
                {error.includes('log in') ? (
                  <p className="mt-3 text-sm">
                    <a href="/login" className="underline hover:no-underline">
                      Sign in
                    </a>{' '}
                    to view your recent activity.
                  </p>
                ) : (
                  <Button
                    variant="link"
                    size="sm"
                    onClick={handleRefresh}
                    className="h-auto p-0 mt-2 text-destructive"
                  >
                    Try again
                  </Button>
                )}
              </div>
            </div>
          )}

          {/* Empty State */}
          {!hasEntries && !error && (
            <div className="text-center py-12">
              <Sparkles className="h-12 w-12 mx-auto text-muted-foreground/50 mb-4" />
              <p className="text-muted-foreground mb-2">No recent activity</p>
              <p className="text-xs text-muted-foreground">
                Your actions will appear here as you use the app
              </p>
            </div>
          )}

          {/* Activity List */}
          {hasEntries && (
            <ScrollArea className="h-[500px] pr-4">
              <div className="space-y-8">
                {groupedEntries.map((group) => (
                  <div key={group.label} className="space-y-3">
                    <h3 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider sticky top-0 bg-background z-10 py-2 -mx-1 px-1">
                      {group.label}
                    </h3>
                    <div className="space-y-2">
                      {group.entries.map((entry) => (
                        <ActivityEntry key={entry.id} entry={entry} />
                      ))}
                    </div>
                  </div>
                ))}
              </div>

              {entries.length >= maxEntries && (
                <div className="text-center py-6 border-t mt-6">
                  <p className="text-xs text-muted-foreground">
                    Showing the {maxEntries} most recent activities
                  </p>
                </div>
              )}
            </ScrollArea>
          )}
        </CardContent>
      )}
    </Card>
  )
}

export default React.memo(ActivityStream)