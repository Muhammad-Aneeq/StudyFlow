// File: frontend/types/activity.ts
// Description: TypeScript types for Activity Stream entities matching backend API schemas

/**
 * Event types for activity stream entries
 */
export type EventType =
  | 'task_created'
  | 'task_updated'
  | 'task_completed'
  | 'task_deleted'
  | 'strategist_analysis'
  | 'timekeeper_schedule'
  | 'deadline_reminder'
  | 'overdue_alert'

/**
 * Metadata for activity entries
 * Flexible structure to accommodate different event types
 */
export interface ActivityEntryMetadata {
  // Task-related metadata
  task_title?: string
  priority?: 'low' | 'medium' | 'high'
  due_date?: string

  // AI agent metadata
  insight_count?: number
  tasks_analyzed?: number
  confidence_score?: number
  blocks_scheduled?: number
  tasks_scheduled?: number
  total_study_hours?: number

  // Reminder/alert metadata
  hours_until_due?: number
  days_overdue?: number

  // Allow additional fields
  [key: string]: any
}

/**
 * Activity stream entry
 * Represents a single event in the chronological feed
 */
export interface ActivityEntry {
  id: string
  user_id: string
  task_id?: string | null
  event_type: EventType
  description: string
  metadata: ActivityEntryMetadata
  created_at: string // ISO 8601 datetime string
}

/**
 * Response from GET /api/v1/activity
 */
export interface ActivityListResponse {
  entries: ActivityEntry[]
  total: number
  page: number
  page_size: number
}

/**
 * Query parameters for filtering activity stream
 */
export interface ActivityFilters {
  event_types?: EventType[]
  days?: number
  limit?: number
  offset?: number
}

/**
 * Date group label types
 */
export type DateGroupLabel = 'Today' | 'Yesterday' | 'This Week' | 'Last Week' | string

/**
 * Grouped activities by date
 */
export interface GroupedActivities {
  label: DateGroupLabel
  entries: ActivityEntry[]
}
