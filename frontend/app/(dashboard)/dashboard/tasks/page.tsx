// File: frontend/app/(dashboard)/tasks/page.tsx
// Description: Tasks page with CRUD operations, filtering, and sorting

'use client'

import { useState, useEffect } from 'react'
import { Plus, Filter, SortAsc } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { TaskList } from '@/components/tasks/TaskList'
import { TaskDialog } from '@/components/tasks/TaskDialog'
import { DeleteTaskDialog } from '@/components/tasks/DeleteTaskDialog'
import { getTasks, createTask, updateTask, deleteTask, toggleTaskCompletion } from '@/lib/api/tasks'
import { getCourses } from '@/lib/api/courses'
import { transformTaskFormToCreate } from '@/lib/validation/task-validation'
import type { Task } from '@/types/task'
import type { Course } from '@/types/course'
import type { TaskFormInput } from '@/lib/validation/task-validation'

export default function TasksPage() {
  // State management
  const [tasks, setTasks] = useState<Task[]>([])
  const [courses, setCourses] = useState<Course[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Dialog state
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false)
  const [editingTask, setEditingTask] = useState<Task | null>(null)
  const [deletingTask, setDeletingTask] = useState<Task | null>(null)

  // Fetch tasks and courses on mount
  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const [tasksResponse, coursesResponse] = await Promise.all([
        getTasks(),
        getCourses(),
      ])
      setTasks(tasksResponse.items)
      setCourses(coursesResponse)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load data')
    } finally {
      setIsLoading(false)
    }
  }

  // Create task handler
  const handleCreateTask = async (data: TaskFormInput) => {
    try {
      const taskData = transformTaskFormToCreate(data)
      const newTask = await createTask(taskData)

      // Optimistic update: add task to list immediately
      setTasks((prev) => [newTask, ...prev])

      // Show success message (you can add toast notification here)
      console.log('Task created successfully:', newTask.title)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to create task'
      setError(message)
      throw err // Re-throw to let dialog handle it
    }
  }

  // Update task handler
  const handleUpdateTask = async (data: TaskFormInput) => {
    if (!editingTask) return

    try {
      const updateData = {
        ...data,
        due_date: data.due_date.toISOString(),
      }
      const updatedTask = await updateTask(editingTask.id, updateData)

      // Optimistic update: update task in list
      setTasks((prev) =>
        prev.map((task) => (task.id === updatedTask.id ? updatedTask : task))
      )

      setEditingTask(null)
      console.log('Task updated successfully:', updatedTask.title)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to update task'
      setError(message)
      throw err
    }
  }

  // Delete task handler
  const handleDeleteTask = async (task: Task) => {
    try {
      await deleteTask(task.id)

      // Optimistic update: remove task from list
      setTasks((prev) => prev.filter((t) => t.id !== task.id))

      console.log('Task deleted successfully:', task.title)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to delete task'
      setError(message)
      throw err
    }
  }

  // Toggle completion handler
  const handleToggleComplete = async (task: Task) => {
    try {
      const updatedTask = await toggleTaskCompletion(task)

      // Optimistic update: update task in list
      setTasks((prev) =>
        prev.map((t) => (t.id === updatedTask.id ? updatedTask : t))
      )

      console.log(`Task ${updatedTask.completed ? 'completed' : 'reopened'}:`, task.title)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to update task'
      setError(message)
    }
  }

  // Loading state
  if (isLoading) {
    return (
      <div className="flex h-[50vh] items-center justify-center">
        <div className="text-center">
          <div className="mx-auto h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
          <p className="mt-4 text-sm text-muted-foreground">Loading tasks...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-4 md:space-y-6">
      {/* Page Header - responsive layout */}
      <div className="flex flex-col gap-3 md:gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div className="min-w-0 flex-1">
          <h1 className="text-2xl md:text-3xl font-bold tracking-tight">Tasks</h1>
          <p className="text-sm md:text-base text-muted-foreground mt-1">
            Manage your academic tasks and assignments
          </p>
        </div>
        {/* Mobile: Full width button, Desktop: Auto width */}
        <Button
          onClick={() => setIsCreateDialogOpen(true)}
          size="lg"
          className="w-full sm:w-auto min-h-touch md:min-h-0"
        >
          <Plus className="mr-2 h-4 w-4" />
          Create Task
        </Button>
      </div>

      {/* Error Message */}
      {error && (
        <div className="rounded-md bg-destructive/10 p-3 md:p-4 text-sm text-destructive">
          {error}
        </div>
      )}

      {/* Task Stats - responsive grid */}
      <div className="grid gap-3 md:gap-4 grid-cols-3">
        <div className="rounded-lg border p-3 md:p-4">
          <div className="text-xl md:text-2xl font-bold">{tasks.length}</div>
          <div className="text-xs md:text-sm text-muted-foreground mt-1">Total Tasks</div>
        </div>
        <div className="rounded-lg border p-3 md:p-4">
          <div className="text-xl md:text-2xl font-bold">
            {tasks.filter((t) => !t.completed).length}
          </div>
          <div className="text-xs md:text-sm text-muted-foreground mt-1">Active</div>
        </div>
        <div className="rounded-lg border p-3 md:p-4">
          <div className="text-xl md:text-2xl font-bold">
            {tasks.filter((t) => t.completed).length}
          </div>
          <div className="text-xs md:text-sm text-muted-foreground mt-1">Completed</div>
        </div>
      </div>

      {/* Tasks List */}
      <TaskList
        tasks={tasks}
        courses={courses}
        onEdit={setEditingTask}
        onDelete={setDeletingTask}
        onToggleComplete={handleToggleComplete}
        groupByCourse={false}
        emptyMessage="Get started by creating your first task!"
      />

      {/* Create Task Dialog */}
      <TaskDialog
        courses={courses}
        open={isCreateDialogOpen}
        onOpenChange={setIsCreateDialogOpen}
        onSubmit={handleCreateTask}
      />

      {/* Edit Task Dialog */}
      <TaskDialog
        task={editingTask || undefined}
        courses={courses}
        open={!!editingTask}
        onOpenChange={(open) => !open && setEditingTask(null)}
        onSubmit={handleUpdateTask}
      />

      {/* Delete Confirmation Dialog */}
      <DeleteTaskDialog
        task={deletingTask}
        open={!!deletingTask}
        onOpenChange={(open) => !open && setDeletingTask(null)}
        onConfirm={handleDeleteTask}
      />
    </div>
  )
}
