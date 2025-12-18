// File: frontend/components/tasks/TaskDialog.tsx
// Description: Dialog wrapper for task creation and editing

'use client'

import { useState } from 'react'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { TaskForm } from './TaskForm'
import type { Task } from '@/types/task'
import type { Course } from '@/types/course'
import type { TaskFormInput } from '@/lib/validation/task-validation'

interface TaskDialogProps {
  task?: Task
  courses: Course[]
  open: boolean
  onOpenChange: (open: boolean) => void
  onSubmit: (data: TaskFormInput) => void | Promise<void>
}

export function TaskDialog({
  task,
  courses,
  open,
  onOpenChange,
  onSubmit,
}: TaskDialogProps) {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const isEditMode = !!task

  const handleSubmit = async (data: TaskFormInput) => {
    setIsSubmitting(true)
    try {
      await onSubmit(data)
      onOpenChange(false)
    } catch (error) {
      // Error is handled by parent component
      console.error('Failed to submit task:', error)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl max-h-[calc(100vh-4rem)] md:max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-lg md:text-xl pr-8">
            {isEditMode ? 'Edit Task' : 'Create New Task'}
          </DialogTitle>
          <DialogDescription className="text-sm">
            {isEditMode
              ? 'Update task details below'
              : 'Fill in the details to create a new task'}
          </DialogDescription>
        </DialogHeader>
        <TaskForm
          task={task}
          courses={courses}
          onSubmit={handleSubmit}
          onCancel={() => onOpenChange(false)}
          isLoading={isSubmitting}
        />
      </DialogContent>
    </Dialog>
  )
}
