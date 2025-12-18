// File: frontend/components/activity/ActivityEntry.tsx
// Description: Individual activity entry component with icon, description, and timestamp

'use client'

import * as React from 'react'
import { useRouter } from 'next/navigation'
import {
  Plus,
  Edit,
  CheckCircle,
  Trash,
  Brain,
  Calendar,
  Bell,
  AlertTriangle,
  LucideIcon,
} from 'lucide-react'
import { formatDistanceToNow, format, isToday, isYesterday } from 'date-fns'

import { cn } from '@/lib/utils'
import { Badge } from '@/components/ui/badge'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip'
import type { ActivityEntry as ActivityEntryType, EventType } from '@/types/activity'

/**
 * Event configuration mapping
 * Defines icon, color, and label for each event type
 */
interface EventConfig {
  icon: LucideIcon
  color: string
  bgColor: string
  label: string
}

const EVENT_CONFIG: Record<EventType, EventConfig> = {
  task_created: {
    icon: Plus,
    color: 'text-green-600',
    bgColor: 'bg-green-100 dark:bg-green-950',
    label: 'Created',
  },
  task_updated: {
    icon: Edit,
    color: 'text-blue-600',
    bgColor: 'bg-blue-100 dark:bg-blue-950',
    label: 'Updated',
  },
  task_completed: {
    icon: CheckCircle,
    color: 'text-green-700',
    bgColor: 'bg-green-100 dark:bg-green-950',
    label: 'Completed',
  },
  task_deleted: {
    icon: Trash,
    color: 'text-red-600',
    bgColor: 'bg-red-100 dark:bg-red-950',
    label: 'Deleted',
  },
  strategist_analysis: {
    icon: Brain,
    color: 'text-purple-600',
    bgColor: 'bg-purple-100 dark:bg-purple-950',
    label: 'AI Analysis',
  },
  timekeeper_schedule: {
    icon: Calendar,
    color: 'text-blue-600',
    bgColor: 'bg-blue-100 dark:bg-blue-950',
    label: 'Schedule',
  },
  deadline_reminder: {
    icon: Bell,
    color: 'text-yellow-600',
    bgColor: 'bg-yellow-100 dark:bg-yellow-950',
    label: 'Reminder',
  },
  overdue_alert: {
    icon: AlertTriangle,
    color: 'text-red-700',
    bgColor: 'bg-red-100 dark:bg-red-950',
    label: 'Overdue',
  },
}

/**
 * Format relative timestamp
 * Shows "Just now", "2 minutes ago", "Yesterday at 3:00 PM", etc.
 */
function formatTimestamp(dateString: string): string {
  const date = new Date(dateString)
  const now = new Date()
  const diffInMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60))

  // Just now (< 1 minute)
  if (diffInMinutes < 1) {
    return 'Just now'
  }

  // Recent (< 24 hours)
  if (diffInMinutes < 60 * 24) {
    return formatDistanceToNow(date, { addSuffix: true })
  }

  // Yesterday
  if (isYesterday(date)) {
    return `Yesterday at ${format(date, 'h:mm a')}`
  }

  // Today (shouldn't happen given the 24h check above, but just in case)
  if (isToday(date)) {
    return `Today at ${format(date, 'h:mm a')}`
  }

  // Older dates
  return format(date, 'MMM d, yyyy')
}

/**
 * Format metadata for tooltip or sub-text
 */
function formatMetadata(entry: ActivityEntryType): string | null {
  const { metadata, event_type } = entry

  // Task events
  if (event_type.startsWith('task_')) {
    const parts: string[] = []

    if (metadata.priority) {
      parts.push(`${metadata.priority} priority`)
    }

    if (metadata.due_date) {
      const dueDate = new Date(metadata.due_date)
      if (isToday(dueDate)) {
        parts.push('Due today')
      } else if (formatDistanceToNow(dueDate, { addSuffix: false }).includes('1 day')) {
        parts.push('Due tomorrow')
      } else {
        parts.push(`Due ${format(dueDate, 'MMM d')}`)
      }
    }

    return parts.length > 0 ? parts.join(', ') : null
  }

  // AI Strategist
  if (event_type === 'strategist_analysis') {
    const parts: string[] = []

    if (metadata.tasks_analyzed !== undefined) {
      parts.push(`${metadata.tasks_analyzed} tasks analyzed`)
    }

    if (metadata.confidence_score !== undefined) {
      parts.push(`${Math.round(metadata.confidence_score * 100)}% confidence`)
    }

    return parts.length > 0 ? parts.join(', ') : null
  }

  // AI Timekeeper
  if (event_type === 'timekeeper_schedule') {
    const parts: string[] = []

    if (metadata.blocks_scheduled !== undefined) {
      parts.push(`${metadata.blocks_scheduled} blocks`)
    }

    if (metadata.total_study_hours !== undefined) {
      parts.push(`${metadata.total_study_hours}h total`)
    }

    return parts.length > 0 ? parts.join(', ') : null
  }

  // Reminders and alerts
  if (event_type === 'deadline_reminder' && metadata.hours_until_due !== undefined) {
    return `${metadata.hours_until_due}h until deadline`
  }

  if (event_type === 'overdue_alert' && metadata.days_overdue !== undefined) {
    return `${metadata.days_overdue} day${metadata.days_overdue !== 1 ? 's' : ''} overdue`
  }

  return null
}

/**
 * Parse description to highlight task title
 * Converts "Created task: Physics Homework" to "Created task: <strong>Physics Homework</strong>"
 */
function parseDescription(description: string): React.ReactNode {
  // Match patterns like "Created task: Title" or "Updated task: Title"
  const taskPattern = /^(.*?task:\s*)(.+)$/i
  const match = description.match(taskPattern)

  if (match) {
    return (
      <>
        {match[1]}
        <strong className="font-semibold text-foreground">{match[2]}</strong>
      </>
    )
  }

  return description
}

/**
 * ActivityEntry Component Props
 */
interface ActivityEntryProps {
  entry: ActivityEntryType
  className?: string
}

/**
 * ActivityEntry Component
 * Displays a single activity entry with icon, description, timestamp, and metadata
 */
export function ActivityEntry({ entry, className }: ActivityEntryProps) {
  const router = useRouter()
  const config = EVENT_CONFIG[entry.event_type]
  const Icon = config.icon
  const metadata = formatMetadata(entry)
  const isClickable = !!entry.task_id && !entry.event_type.includes('deleted')

  const handleClick = () => {
    if (isClickable && entry.task_id) {
      router.push(`/dashboard/tasks?id=${entry.task_id}`)
    }
  }

  return (
    <TooltipProvider>
      <Tooltip>
        <TooltipTrigger asChild>
          <div
            className={cn(
              'group relative flex items-start gap-3 p-3 rounded-lg transition-colors',
              isClickable && 'cursor-pointer hover:bg-muted/50',
              !isClickable && 'cursor-default',
              className
            )}
            onClick={handleClick}
            role={isClickable ? 'button' : undefined}
            tabIndex={isClickable ? 0 : undefined}
            onKeyDown={
              isClickable
                ? (e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault()
                      handleClick()
                    }
                  }
                : undefined
            }
          >
            {/* Icon with circular background */}
            <div
              className={cn(
                'flex-shrink-0 h-8 w-8 rounded-full flex items-center justify-center',
                config.bgColor
              )}
            >
              <Icon className={cn('h-4 w-4', config.color)} />
            </div>

            {/* Content */}
            <div className="flex-1 min-w-0 space-y-1">
              {/* Description */}
              <p className="text-sm text-muted-foreground leading-tight">
                {parseDescription(entry.description)}
              </p>

              {/* Metadata sub-text */}
              {metadata && (
                <p className="text-xs text-muted-foreground/75">{metadata}</p>
              )}
            </div>

            {/* Timestamp */}
            <div className="flex-shrink-0 text-xs text-muted-foreground/60">
              {formatTimestamp(entry.created_at)}
            </div>
          </div>
        </TooltipTrigger>

        {/* Tooltip with full details */}
        <TooltipContent side="bottom" className="max-w-xs">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <Badge variant="outline" className="text-xs">
                {config.label}
              </Badge>
              <span className="text-xs">{format(new Date(entry.created_at), 'PPp')}</span>
            </div>
            {metadata && <p className="text-xs text-muted-foreground">{metadata}</p>}
            {isClickable && (
              <p className="text-xs text-primary">Click to view task details</p>
            )}
          </div>
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  )
}

// Export ActivityEntry with React.memo for performance
export default React.memo(ActivityEntry)
