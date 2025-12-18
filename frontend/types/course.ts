// File: frontend/types/course.ts
// Description: TypeScript types for Course entities matching backend API schemas

/**
 * Course entity as returned from the API
 * Matches backend Course schema
 */
export interface Course {
  id: string;
  user_id: string;
  name: string;
  color: string; // Hex color code (#RRGGBB)
  description: string | null;
  created_at: string;
  updated_at: string;
  task_count: number; // Computed field
}

/**
 * Extended course statistics
 * Returned from GET /api/v1/courses/{id}
 */
export interface CourseStats {
  total_tasks: number;
  completed_tasks: number;
  pending_tasks: number;
  overdue_count: number;
  total_estimated_hours: number;
}

/**
 * Course with extended statistics
 */
export interface CourseWithStats extends Course {
  stats: CourseStats;
}

/**
 * Data required to create a new course
 * Matches backend CourseCreate schema
 */
export interface CourseCreate {
  name: string;
  color?: string; // Optional, will auto-assign from palette if not provided
  description?: string;
}

/**
 * Data for updating an existing course (all fields optional)
 * Matches backend CourseUpdate schema
 */
export interface CourseUpdate {
  name?: string;
  color?: string;
  description?: string;
}

/**
 * Pagination metadata for course lists
 */
export interface CoursePaginationMeta {
  page: number;
  per_page: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

/**
 * Response from GET /api/v1/courses
 * Backend returns array of courses directly
 */
export type CourseListResponse = Course[]

/**
 * Query parameters for fetching courses
 */
export interface CourseQueryParams {
  page?: number;
  per_page?: number;
  sort_by?: 'name' | 'created_at' | 'task_count';
}

/**
 * Predefined color palette for course selection
 */
export const COURSE_COLOR_PALETTE = [
  '#FF6B6B', // Red
  '#4ECDC4', // Teal
  '#45B7D1', // Blue
  '#FFA07A', // Salmon
  '#98D8C8', // Mint
  '#F7DC6F', // Yellow
  '#BB8FCE', // Purple
  '#85C1E2', // Sky Blue
] as const;

/**
 * Priority to color mapping for UI
 */
export const PRIORITY_COLORS = {
  low: '#98D8C8',    // Green/Mint
  medium: '#F7DC6F', // Yellow
  high: '#FF6B6B',   // Red
} as const;
