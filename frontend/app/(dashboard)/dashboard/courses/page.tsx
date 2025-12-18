// File: frontend/app/(dashboard)/courses/page.tsx
// Description: Courses page with CRUD operations and course management

'use client'

import { useState, useEffect } from 'react'
import { Plus, Trash2, Pencil, BookOpen } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { CourseForm } from '@/components/courses/CourseForm'
import { getCourses, createCourse, updateCourse, deleteCourse } from '@/lib/api/courses'
import type { Course } from '@/types/course'
import type { CourseFormInput } from '@/lib/validation/course-validation'

export default function CoursesPage() {
  // State management
  const [courses, setCourses] = useState<Course[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Dialog state
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false)
  const [editingCourse, setEditingCourse] = useState<Course | null>(null)
  const [deletingCourse, setDeletingCourse] = useState<Course | null>(null)

  // Fetch courses on mount
  useEffect(() => {
    loadCourses()
  }, [])

  const loadCourses = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await getCourses()
      setCourses(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load courses')
    } finally {
      setIsLoading(false)
    }
  }

  // Create course handler
  const handleCreateCourse = async (data: CourseFormInput) => {
    try {
      const newCourse = await createCourse(data)
      setCourses((prev) => [...prev, newCourse])
      console.log('Course created successfully:', newCourse.name)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to create course'
      setError(message)
      throw err
    }
  }

  // Update course handler
  const handleUpdateCourse = async (data: CourseFormInput) => {
    if (!editingCourse) return

    try {
      const updatedCourse = await updateCourse(editingCourse.id, data)
      setCourses((prev) =>
        prev.map((course) => (course.id === updatedCourse.id ? updatedCourse : course))
      )
      setEditingCourse(null)
      console.log('Course updated successfully:', updatedCourse.name)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to update course'
      setError(message)
      throw err
    }
  }

  // Delete course handler
  const handleDeleteCourse = async (course: Course, cascade: boolean = false) => {
    try {
      await deleteCourse(course.id, cascade)
      setCourses((prev) => prev.filter((c) => c.id !== course.id))
      setDeletingCourse(null)
      console.log('Course deleted successfully:', course.name)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to delete course'
      setError(message)
      throw err
    }
  }

  // Loading state
  if (isLoading) {
    return (
      <div className="flex h-[50vh] items-center justify-center">
        <div className="text-center">
          <div className="mx-auto h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
          <p className="mt-4 text-sm text-muted-foreground">Loading courses...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Courses</h1>
          <p className="text-muted-foreground">
            Manage your courses and subjects
          </p>
        </div>
        <Button onClick={() => setIsCreateDialogOpen(true)} size="lg">
          <Plus className="mr-2 h-4 w-4" />
          Create Course
        </Button>
      </div>

      {/* Error Message */}
      {error && (
        <div className="rounded-md bg-destructive/10 p-4 text-sm text-destructive">
          {error}
        </div>
      )}

      {/* Courses Grid */}
      {courses.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border border-dashed p-12 text-center">
          <BookOpen className="h-12 w-12 text-muted-foreground" />
          <h3 className="mt-4 text-lg font-semibold">No courses yet</h3>
          <p className="mt-2 text-sm text-muted-foreground">
            Get started by creating your first course!
          </p>
          <Button onClick={() => setIsCreateDialogOpen(true)} className="mt-4">
            <Plus className="mr-2 h-4 w-4" />
            Create Course
          </Button>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {courses.map((course) => (
            <Card key={course.id} className="group hover:shadow-md transition-shadow">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-2">
                    <div
                      className="h-4 w-4 rounded-full"
                      style={{ backgroundColor: course.color }}
                    />
                    <CardTitle className="line-clamp-1">{course.name}</CardTitle>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {course.description && (
                  <p className="text-sm text-muted-foreground line-clamp-2">
                    {course.description}
                  </p>
                )}
                <div className="mt-3">
                  <Badge variant="secondary">
                    {course.task_count} {course.task_count === 1 ? 'task' : 'tasks'}
                  </Badge>
                </div>
              </CardContent>
              <CardFooter className="gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setEditingCourse(course)}
                  className="flex-1"
                >
                  <Pencil className="mr-1 h-3.5 w-3.5" />
                  Edit
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setDeletingCourse(course)}
                  className="text-destructive hover:text-destructive"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </Button>
              </CardFooter>
            </Card>
          ))}
        </div>
      )}

      {/* Create Course Dialog */}
      <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Create New Course</DialogTitle>
            <DialogDescription>
              Add a new course or subject to organize your tasks
            </DialogDescription>
          </DialogHeader>
          <CourseForm
            onSubmit={async (data) => {
              await handleCreateCourse(data)
              setIsCreateDialogOpen(false)
            }}
            onCancel={() => setIsCreateDialogOpen(false)}
          />
        </DialogContent>
      </Dialog>

      {/* Edit Course Dialog */}
      <Dialog open={!!editingCourse} onOpenChange={(open) => !open && setEditingCourse(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit Course</DialogTitle>
            <DialogDescription>
              Update course details
            </DialogDescription>
          </DialogHeader>
          <CourseForm
            course={editingCourse || undefined}
            onSubmit={handleUpdateCourse}
            onCancel={() => setEditingCourse(null)}
          />
        </DialogContent>
      </Dialog>

      {/* Delete Course Dialog */}
      <Dialog open={!!deletingCourse} onOpenChange={(open) => !open && setDeletingCourse(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Course</DialogTitle>
            <DialogDescription>
              Are you sure you want to delete this course?
            </DialogDescription>
          </DialogHeader>
          {deletingCourse && (
            <>
              <div className="rounded-md bg-muted p-4">
                <div className="flex items-center gap-2">
                  <div
                    className="h-4 w-4 rounded-full"
                    style={{ backgroundColor: deletingCourse.color }}
                  />
                  <p className="font-medium">{deletingCourse.name}</p>
                </div>
                {deletingCourse.task_count > 0 && (
                  <p className="mt-2 text-sm text-destructive">
                    Warning: This course has {deletingCourse.task_count} associated tasks.
                  </p>
                )}
              </div>
              <div className="flex flex-col gap-2 sm:flex-row sm:justify-end">
                <Button
                  variant="outline"
                  onClick={() => setDeletingCourse(null)}
                >
                  Cancel
                </Button>
                {deletingCourse.task_count > 0 ? (
                  <Button
                    variant="destructive"
                    onClick={() => handleDeleteCourse(deletingCourse, true)}
                  >
                    Delete Course & Tasks
                  </Button>
                ) : (
                  <Button
                    variant="destructive"
                    onClick={() => handleDeleteCourse(deletingCourse, false)}
                  >
                    Delete Course
                  </Button>
                )}
              </div>
            </>
          )}
        </DialogContent>
      </Dialog>
    </div>
  )
}
