// File: frontend/types/task.ts
// Description: TypeScript types for Task entities matching backend API schemas

/**
 * Task priority levels
 */
export type TaskPriority = 'low' | 'medium' | 'high';

/**
 * Task entity as returned from the API
 * Matches backend Task schema
 */
export interface Task {
  id: string;
  user_id: string;
  course_id: string;
  title: string;
  description: string | null;
  due_date: string; // ISO 8601 datetime string
  priority: TaskPriority;
  estimated_time_minutes: number;
  completed: boolean;
  completed_at: string | null; // ISO 8601 datetime string
  created_at: string;
  updated_at: string;
}

/**
 * Data required to create a new task
 * Matches backend TaskCreate schema
 */
export interface TaskCreate {
  course_id: string;
  title: string;
  description?: string;
  due_date: string; // ISO 8601 datetime string
  priority: TaskPriority;
  estimated_time_minutes: number;
}

/**
 * Data for updating an existing task (all fields optional)
 * Matches backend TaskUpdate schema
 */
export interface TaskUpdate {
  title?: string;
  description?: string;
  due_date?: string;
  priority?: TaskPriority;
  estimated_time_minutes?: number;
  course_id?: string;
  completed?: boolean;
}

/**
 * Pagination metadata for task lists
 */
export interface TaskPaginationMeta {
  page: number;
  per_page: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

/**
 * Additional metadata for task lists
 */
export interface TaskListMeta {
  total_completed: number;
  total_pending: number;
  overdue_count: number;
}

/**
 * Response from GET /api/v1/tasks
 * Matches backend TaskListResponse schema
 */
export interface TaskListResponse {
  items: Task[];
  total: number;
  page: number;
  page_size: number;
  has_next: boolean;
}

/**
 * Query parameters for fetching tasks
 */
export interface TaskQueryParams {
  course_id?: string | string[];
  completed?: boolean;
  sort_by?: 'due_date' | '-due_date' | 'created_at' | '-created_at' | 'priority' | '-priority' | 'title' | '-title';
  page?: number;
  per_page?: number;
}

/**
 * Filter state for task list UI
 */
export interface TaskFilters {
  courseIds: string[];
  priorities: TaskPriority[];
  completed: 'all' | 'active' | 'completed';
  dueDateFrom?: Date;
  dueDateTo?: Date;
}

/**
 * Sort configuration for task list UI
 */
export interface TaskSort {
  field: 'due_date' | 'created_at' | 'priority' | 'title';
  direction: 'asc' | 'desc';
}
