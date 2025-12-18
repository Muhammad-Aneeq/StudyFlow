// File: frontend/components/ai/TimekeeperSchedule.tsx
// Description: Main AI Timekeeper component with optimized study schedule display

'use client'

import * as React from 'react'
import { useState, useEffect } from 'react'
import {
  Calendar,
  RefreshCw,
  ChevronDown,
  ChevronUp,
  AlertCircle,
  Clock,
  Sparkles,
  TrendingUp,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { ScheduleBlock } from './ScheduleBlock'
import {
  getTimekeeperInsights,
  generateTimekeeperSchedule,
  needsScheduleRefresh,
  formatInsightTimestamp,
  getScheduleExpirationText,
  groupBlocksByDate,
} from '@/lib/api/ai-agents'
import {
  formatScheduleDate,
  areInsightsExpired,
  type TimekeeperInsight,
} from '@/types/ai-insight'

/**
 * Get date display with relative labels (Today, Tomorrow, etc.)
 */
function getDateLabel(dateKey: string): string {
  const blockDate = new Date(dateKey + 'T00:00:00')
  const today = new Date()
  today.setHours(0, 0, 0, 0)

  const tomorrow = new Date(today)
  tomorrow.setDate(tomorrow.getDate() + 1)

  const blockDateNoTime = new Date(blockDate)
  blockDateNoTime.setHours(0, 0, 0, 0)

  if (blockDateNoTime.getTime() === today.getTime()) {
    return 'Today'
  } else if (blockDateNoTime.getTime() === tomorrow.getTime()) {
    return 'Tomorrow'
  }

  return formatScheduleDate(dateKey + 'T00:00:00')
}

/**
 * Main AI Timekeeper component
 * Displays optimized study schedule with timeline view, reasoning, and statistics
 */
export function TimekeeperSchedule() {
  const [schedule, setSchedule] = useState<TimekeeperInsight | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isGenerating, setIsGenerating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [isReasoningExpanded, setIsReasoningExpanded] = useState(false)

  // Fetch schedule on mount
  useEffect(() => {
    loadSchedule()
  }, [])

  /**
   * Load existing schedule from API
   */
  const loadSchedule = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const data = await getTimekeeperInsights()
      setSchedule(data)
    } catch (err: any) {
      // Check if it's an authentication error (401)
      if (err?.response?.status === 401) {
        setError('Please log in to view your schedule')
      } else {
        setError(err instanceof Error ? err.message : 'Failed to load schedule')
      }
    } finally {
      setIsLoading(false)
    }
  }

  /**
   * Generate new schedule
   */
  const handleGenerateSchedule = async () => {
    setIsGenerating(true)
    setError(null)
    try {
      const data = await generateTimekeeperSchedule()
      setSchedule(data)
      setIsReasoningExpanded(true) // Auto-expand reasoning when new schedule arrives
    } catch (err: any) {
      // Check if it's an authentication error (401)
      if (err?.response?.status === 401) {
        setError('Please log in to generate a schedule')
      } else {
        setError(err instanceof Error ? err.message : 'Failed to generate schedule')
      }
    } finally {
      setIsGenerating(false)
    }
  }

  // Loading state
  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Calendar className="h-5 w-5 text-blue-600" />
            <CardTitle className="text-lg">AI Timekeeper</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col items-center justify-center py-8">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
            <p className="mt-4 text-sm text-muted-foreground">Loading schedule...</p>
          </div>
        </CardContent>
      </Card>
    )
  }

  // Empty state - no schedule yet
  if (!schedule) {
    return (
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Calendar className="h-5 w-5 text-blue-600" />
            <CardTitle className="text-lg">AI Timekeeper</CardTitle>
          </div>
          <CardDescription>Get an optimized study schedule for your tasks</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-6">
            <Clock className="h-12 w-12 mx-auto text-muted-foreground/50 mb-3" />
            <p className="text-sm text-muted-foreground mb-4">
              No schedule generated yet. Let the AI create an optimized study plan that fits your
              tasks and deadlines.
            </p>
            <Button onClick={handleGenerateSchedule} disabled={isGenerating} size="sm">
              {isGenerating ? (
                <>
                  <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                  Generating your schedule...
                </>
              ) : (
                <>
                  <Calendar className="mr-2 h-4 w-4" />
                  Generate Schedule
                </>
              )}
            </Button>
          </div>
        </CardContent>
      </Card>
    )
  }

  const isExpired = areInsightsExpired(schedule.expires_at)
  const needsRefresh = needsScheduleRefresh(schedule)
  const hasBlocks = schedule.schedule_blocks.length > 0

  // Group blocks by date for timeline view
  const blocksByDate = groupBlocksByDate(schedule.schedule_blocks)
  const sortedDates = Array.from(blocksByDate.keys()).sort()

  return (
    <Card className="relative overflow-hidden">
      {/* Gradient header decoration */}
      <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-blue-500 via-cyan-500 to-teal-500" />

      <CardHeader>
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-2 flex-1 min-w-0">
            <Calendar className="h-5 w-5 text-blue-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1 min-w-0">
              <CardTitle className="text-lg">The Timekeeper AI</CardTitle>
              <CardDescription className="mt-1">
                Your optimized study schedule powered by AI
              </CardDescription>
            </div>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={handleGenerateSchedule}
            disabled={isGenerating}
            className="flex-shrink-0"
          >
            {isGenerating ? (
              <>
                <RefreshCw className="mr-2 h-3 w-3 animate-spin" />
                Generating...
              </>
            ) : (
              <>
                <RefreshCw className="mr-2 h-3 w-3" />
                Regenerate
              </>
            )}
          </Button>
        </div>

        {/* Schedule statistics */}
        <div className="flex flex-wrap items-center gap-3 pt-3">
          {/* Total study hours */}
          <div className="flex items-center gap-1.5 text-sm">
            <Clock className="h-4 w-4 text-blue-600" />
            <span className="font-semibold">{schedule.total_study_hours}h</span>
            <span className="text-muted-foreground">study time</span>
          </div>

          {/* Total tasks */}
          <div className="flex items-center gap-1.5 text-sm">
            <TrendingUp className="h-4 w-4 text-green-600" />
            <span className="font-semibold">{schedule.total_tasks_scheduled}</span>
            <span className="text-muted-foreground">tasks scheduled</span>
          </div>

          {/* Expiration */}
          <span className="text-xs text-muted-foreground">
            {isExpired ? (
              <Badge variant="destructive" className="text-xs">
                Expired
              </Badge>
            ) : (
              getScheduleExpirationText(schedule)
            )}
          </span>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Error message */}
        {error && (
          <div className="rounded-md bg-destructive/10 p-3 text-sm text-destructive flex items-start gap-2">
            <AlertCircle className="h-4 w-4 flex-shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        {/* AI Reasoning section */}
        <div>
          <button
            onClick={() => setIsReasoningExpanded(!isReasoningExpanded)}
            className="flex items-center justify-between w-full text-left group"
          >
            <h4 className="text-sm font-semibold text-foreground group-hover:text-primary transition-colors">
              AI Reasoning
            </h4>
            {isReasoningExpanded ? (
              <ChevronUp className="h-4 w-4 text-muted-foreground" />
            ) : (
              <ChevronDown className="h-4 w-4 text-muted-foreground" />
            )}
          </button>

          {isReasoningExpanded && (
            <div className="mt-2 p-3 rounded-lg bg-muted/50 text-sm text-foreground leading-relaxed">
              {schedule.reasoning}
            </div>
          )}
        </div>

        {/* Timeline view - Schedule blocks grouped by date */}
        {hasBlocks && (
          <div>
            <h4 className="text-sm font-semibold text-foreground mb-3">
              Your Study Schedule
            </h4>
            <ScrollArea className="h-[500px] pr-4">
              <div className="space-y-6">
                {sortedDates.map((dateKey) => {
                  const dayBlocks = blocksByDate.get(dateKey) || []
                  const dateLabel = getDateLabel(dateKey)
                  const fullDate = formatScheduleDate(dateKey + 'T00:00:00')

                  return (
                    <div key={dateKey} className="space-y-3">
                      {/* Date header */}
                      <div className="sticky top-0 bg-background pb-2 border-b">
                        <div className="flex items-baseline gap-2">
                          <h5 className="font-semibold text-base text-foreground">
                            {dateLabel}
                          </h5>
                          {dateLabel !== fullDate && (
                            <span className="text-sm text-muted-foreground">{fullDate}</span>
                          )}
                        </div>
                        <p className="text-xs text-muted-foreground mt-1">
                          {dayBlocks.length} block{dayBlocks.length !== 1 ? 's' : ''}
                        </p>
                      </div>

                      {/* Blocks for this day */}
                      <div className="space-y-2 pl-4 border-l-2 border-muted">
                        {dayBlocks.map((block, index) => (
                          <ScheduleBlock
                            key={`${block.task_id}-${block.start_time}-${index}`}
                            block={block}
                            onClick={
                              block.block_type === 'study'
                                ? () => {
                                    // TODO: Navigate to task detail or open task modal
                                    console.log('View task:', block.task_id)
                                  }
                                : undefined
                            }
                          />
                        ))}
                      </div>
                    </div>
                  )
                })}
              </div>
            </ScrollArea>
          </div>
        )}

        {/* No blocks message */}
        {!hasBlocks && (
          <div className="text-center py-6">
            <Sparkles className="h-12 w-12 mx-auto text-muted-foreground/50 mb-3" />
            <p className="text-sm text-muted-foreground">
              No tasks to schedule. Add some tasks with due dates to get started!
            </p>
          </div>
        )}

        {/* Refresh suggestion */}
        {needsRefresh && !isGenerating && (
          <div className="rounded-md bg-blue-50 dark:bg-blue-950/20 p-3 text-sm text-blue-900 dark:text-blue-100">
            <div className="flex items-start gap-2">
              <AlertCircle className="h-4 w-4 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium">Schedule may be outdated</p>
                <p className="text-blue-700 dark:text-blue-300 mt-1">
                  Click &quot;Regenerate&quot; to update your schedule based on current tasks and deadlines.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Last updated */}
        <div className="text-xs text-muted-foreground text-center pt-2 border-t">
          Last updated {formatInsightTimestamp(schedule.created_at)}
        </div>
      </CardContent>
    </Card>
  )
}
