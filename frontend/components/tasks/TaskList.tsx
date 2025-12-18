// File: frontend/components/tasks/TaskList.tsx
// Description: Task list component with grouping, filtering, and empty states

'use client'

import { TaskCard } from './TaskCard'
import type { Task } from '@/types/task'
import type { Course } from '@/types/course'

interface TaskListProps {
  tasks: Task[]
  courses: Course[]
  onEdit?: (task: Task) => void
  onDelete?: (task: Task) => void
  onToggleComplete?: (task: Task) => void | Promise<void>
  groupByCourse?: boolean
  emptyMessage?: string
}

export function TaskList({
  tasks,
  courses,
  onEdit,
  onDelete,
  onToggleComplete,
  groupByCourse = false,
  emptyMessage = 'No tasks found',
}: TaskListProps) {
  // Create a course lookup map for efficient access
  const courseMap = new Map(courses.map((course) => [course.id, course]))

  // Empty state - responsive padding
  if (tasks.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center rounded-lg border border-dashed px-4 py-12 md:p-12 text-center">
        <div className="mx-auto max-w-md">
          <h3 className="text-base md:text-lg font-semibold">No tasks yet</h3>
          <p className="mt-2 text-sm text-muted-foreground">{emptyMessage}</p>
        </div>
      </div>
    )
  }

  // Group tasks by course if requested
  if (groupByCourse) {
    const tasksByCourse = new Map<string, Task[]>()

    tasks.forEach((task) => {
      const existing = tasksByCourse.get(task.course_id) || []
      tasksByCourse.set(task.course_id, [...existing, task])
    })

    return (
      <div className="space-y-6 md:space-y-8">
        {Array.from(tasksByCourse.entries()).map(([courseId, courseTasks]) => {
          const course = courseMap.get(courseId)
          return (
            <div key={courseId} className="space-y-3 md:space-y-4">
              {/* Course Header - responsive sizing */}
              {course && (
                <div className="flex items-center gap-2 flex-wrap">
                  <div
                    className="h-3 w-3 md:h-4 md:w-4 rounded-full flex-shrink-0"
                    style={{ backgroundColor: course.color }}
                  />
                  <h3 className="text-base md:text-lg font-semibold">{course.name}</h3>
                  <span className="text-xs md:text-sm text-muted-foreground">
                    ({courseTasks.length} {courseTasks.length === 1 ? 'task' : 'tasks'})
                  </span>
                </div>
              )}

              {/* Tasks Grid - responsive columns:
                  Mobile: 1 column
                  Tablet: 2 columns
                  Desktop: 2-3 columns based on screen width */}
              <div className="grid gap-3 md:gap-4 grid-cols-1 md:grid-cols-2 xl:grid-cols-3">
                {courseTasks.map((task) => (
                  <TaskCard
                    key={task.id}
                    task={task}
                    course={course}
                    onEdit={onEdit}
                    onDelete={onDelete}
                    onToggleComplete={onToggleComplete}
                  />
                ))}
              </div>
            </div>
          )
        })}
      </div>
    )
  }

  // Flat task list (no grouping) - responsive grid
  return (
    <div className="grid gap-3 md:gap-4 grid-cols-1 md:grid-cols-2 xl:grid-cols-3">
      {tasks.map((task) => {
        const course = courseMap.get(task.course_id)
        return (
          <TaskCard
            key={task.id}
            task={task}
            course={course}
            onEdit={onEdit}
            onDelete={onDelete}
            onToggleComplete={onToggleComplete}
          />
        )
      })}
    </div>
  )
}
