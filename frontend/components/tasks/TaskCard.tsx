// File: frontend/components/tasks/TaskCard.tsx
// Description: Task card component with priority badges, actions, and completion toggle

'use client'

import { formatDistanceToNow } from 'date-fns'
import { Clock, Calendar, Pencil, Trash2, CheckCircle2, Circle } from 'lucide-react'

import { Card, CardContent, CardFooter, CardHeader } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Checkbox } from '@/components/ui/checkbox'
import { cn } from '@/lib/utils'
import type { Task } from '@/types/task'
import type { Course } from '@/types/course'

interface TaskCardProps {
  task: Task
  course?: Course
  onEdit?: (task: Task) => void
  onDelete?: (task: Task) => void
  onToggleComplete?: (task: Task) => void | Promise<void>
  className?: string
}

const PRIORITY_CONFIG = {
  high: {
    label: 'High',
    variant: 'destructive' as const,
    bgColor: 'bg-red-50',
    borderColor: 'border-l-red-500',
  },
  medium: {
    label: 'Medium',
    variant: 'warning' as const,
    bgColor: 'bg-yellow-50',
    borderColor: 'border-l-yellow-500',
  },
  low: {
    label: 'Low',
    variant: 'success' as const,
    bgColor: 'bg-green-50',
    borderColor: 'border-l-green-500',
  },
}

export function TaskCard({
  task,
  course,
  onEdit,
  onDelete,
  onToggleComplete,
  className,
}: TaskCardProps) {
  const priorityConfig = PRIORITY_CONFIG[task.priority]
  const dueDate = new Date(task.due_date)
  const isOverdue = dueDate < new Date() && !task.completed
  const hoursEstimate = Math.round(task.estimated_time_minutes / 60 * 10) / 10

  const handleCheckboxChange = (checked: boolean) => {
    if (onToggleComplete) {
      onToggleComplete(task)
    }
  }

  return (
    <Card
      className={cn(
        'group relative transition-all hover:shadow-md active:shadow-sm',
        'border-l-4',
        priorityConfig.borderColor,
        task.completed && 'opacity-60',
        className
      )}
    >
      <CardHeader className="pb-3 px-4 pt-4 md:px-5 md:pt-5">
        <div className="flex items-start gap-3">
          {/* Completion Checkbox - touch-friendly on mobile */}
          <div className="pt-0.5 min-w-[24px]">
            <Checkbox
              checked={task.completed}
              onCheckedChange={handleCheckboxChange}
              disabled={!onToggleComplete}
              aria-label={task.completed ? 'Mark as incomplete' : 'Mark as complete'}
              className="h-5 w-5 md:h-4 md:w-4" // Larger on mobile for touch
            />
          </div>

          {/* Task Title and Info */}
          <div className="flex-1 min-w-0">
            <h3
              className={cn(
                'font-semibold text-base md:text-lg leading-tight',
                task.completed && 'line-through text-muted-foreground'
              )}
            >
              {task.title}
            </h3>

            {/* Course Badge */}
            {course && (
              <div className="mt-1.5 flex items-center gap-1.5">
                <div
                  className="h-2 w-2 rounded-full flex-shrink-0"
                  style={{ backgroundColor: course.color }}
                />
                <span className="text-xs text-muted-foreground truncate">
                  {course.name}
                </span>
              </div>
            )}
          </div>

          {/* Priority Badge - responsive sizing */}
          <Badge
            variant={priorityConfig.variant}
            className="shrink-0 text-xs px-2 py-0.5 md:px-2.5 md:py-1"
          >
            {priorityConfig.label}
          </Badge>
        </div>
      </CardHeader>

      {task.description && (
        <CardContent className="pb-3 pt-0 px-4 md:px-5">
          <p className={cn(
            'text-sm text-muted-foreground line-clamp-2 md:line-clamp-3',
            task.completed && 'line-through'
          )}>
            {task.description}
          </p>
        </CardContent>
      )}

      <CardFooter className="flex-col items-stretch gap-3 pt-0 px-4 pb-4 md:px-5 md:pb-5">
        {/* Task Metadata - responsive wrapping */}
        <div className="flex flex-wrap items-center gap-x-3 md:gap-x-4 gap-y-2 text-xs text-muted-foreground">
          {/* Due Date */}
          <div className={cn(
            'flex items-center gap-1.5',
            isOverdue && 'text-destructive font-medium'
          )}>
            <Calendar className="h-3.5 w-3.5 flex-shrink-0" />
            <span className="whitespace-nowrap">
              {isOverdue && !task.completed && 'Overdue: '}
              {formatDistanceToNow(dueDate, { addSuffix: true })}
            </span>
          </div>

          {/* Estimated Time */}
          <div className="flex items-center gap-1.5">
            <Clock className="h-3.5 w-3.5 flex-shrink-0" />
            <span className="whitespace-nowrap">{hoursEstimate}h estimated</span>
          </div>

          {/* Completed At */}
          {task.completed && task.completed_at && (
            <div className="flex items-center gap-1.5 text-green-600 w-full md:w-auto">
              <CheckCircle2 className="h-3.5 w-3.5 flex-shrink-0" />
              <span className="truncate md:whitespace-nowrap">
                Completed {formatDistanceToNow(new Date(task.completed_at), { addSuffix: true })}
              </span>
            </div>
          )}
        </div>

        {/* Action Buttons - touch-friendly sizing */}
        <div className="flex items-center gap-2">
          {onEdit && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => onEdit(task)}
              className={cn(
                'flex-1 min-h-[44px] md:min-h-[36px]', // Touch-friendly height on mobile
                'text-sm font-medium'
              )}
            >
              <Pencil className="mr-1.5 md:mr-1 h-4 w-4 md:h-3.5 md:w-3.5" />
              <span>Edit</span>
            </Button>
          )}
          {onDelete && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => onDelete(task)}
              className={cn(
                'text-destructive hover:text-destructive hover:bg-destructive/10 active:bg-destructive/20',
                'min-h-[44px] md:min-h-[36px] min-w-[44px] md:min-w-[36px]', // Touch-friendly on mobile
                'px-3 md:px-2'
              )}
              aria-label="Delete task"
            >
              <Trash2 className="h-4 w-4 md:h-3.5 md:w-3.5" />
              <span className="sr-only">Delete</span>
            </Button>
          )}
        </div>
      </CardFooter>
    </Card>
  )
}
