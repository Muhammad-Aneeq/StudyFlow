// File: frontend/components/courses/CourseForm.tsx
// Description: Form component for creating and editing courses with color picker

'use client'

import { useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'

import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/ui/form'
import { courseFormSchema, type CourseFormInput, COURSE_COLOR_PALETTE } from '@/lib/validation/course-validation'
import type { Course } from '@/types/course'
import { cn } from '@/lib/utils'

interface CourseFormProps {
  course?: Course
  onSubmit: (data: CourseFormInput) => void | Promise<void>
  onCancel?: () => void
  isLoading?: boolean
}

export function CourseForm({ course, onSubmit, onCancel, isLoading = false }: CourseFormProps) {
  const isEditMode = !!course

  // Initialize form with react-hook-form and Zod validation
  const form = useForm<CourseFormInput>({
    resolver: zodResolver(courseFormSchema),
    defaultValues: {
      name: course?.name || '',
      color: course?.color || '#FF6B6B',
      description: course?.description || '',
    },
  })

  // Reset form when course changes (for edit mode)
  useEffect(() => {
    if (course) {
      form.reset({
        name: course.name,
        color: course.color,
        description: course.description || '',
      })
    }
  }, [course, form])

  // Handle form submission
  const handleSubmit = async (data: CourseFormInput) => {
    await onSubmit(data)
  }

  // Watch selected color for preview
  const selectedColor = form.watch('color')

  return (
    <Form {...form}>
      <form onSubmit={form.handleSubmit(handleSubmit)} className="space-y-6">
        {/* Name Field */}
        <FormField
          control={form.control}
          name="name"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Course Name *</FormLabel>
              <FormControl>
                <Input
                  placeholder="e.g., Computer Science 101"
                  {...field}
                  disabled={isLoading}
                  autoFocus
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />

        {/* Color Picker Field */}
        <FormField
          control={form.control}
          name="color"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Color *</FormLabel>
              <div className="space-y-3">
                {/* Predefined Color Palette */}
                <div className="grid grid-cols-4 gap-2 sm:grid-cols-8">
                  {COURSE_COLOR_PALETTE.map((colorOption) => (
                    <button
                      key={colorOption.value}
                      type="button"
                      onClick={() => field.onChange(colorOption.value)}
                      className={cn(
                        'group relative h-10 w-10 rounded-md transition-all hover:scale-110',
                        selectedColor === colorOption.value &&
                          'ring-2 ring-primary ring-offset-2'
                      )}
                      style={{ backgroundColor: colorOption.value }}
                      disabled={isLoading}
                      title={colorOption.name}
                    >
                      {selectedColor === colorOption.value && (
                        <div className="absolute inset-0 flex items-center justify-center">
                          <svg
                            className="h-5 w-5 text-white drop-shadow-md"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                          >
                            <path
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              strokeWidth={3}
                              d="M5 13l4 4L19 7"
                            />
                          </svg>
                        </div>
                      )}
                      <span className="sr-only">{colorOption.name}</span>
                    </button>
                  ))}
                </div>

                {/* Custom Color Input */}
                <div className="flex items-center gap-2">
                  <FormControl>
                    <div className="flex items-center gap-2">
                      <input
                        type="color"
                        value={field.value}
                        onChange={(e) => field.onChange(e.target.value.toUpperCase())}
                        className="h-10 w-10 cursor-pointer rounded-md border border-input"
                        disabled={isLoading}
                      />
                      <Input
                        type="text"
                        placeholder="#FF6B6B"
                        value={field.value}
                        onChange={(e) => field.onChange(e.target.value.toUpperCase())}
                        className="w-28 font-mono text-sm"
                        disabled={isLoading}
                      />
                    </div>
                  </FormControl>
                </div>
              </div>
              <FormDescription>
                Choose from the palette or enter a custom hex color
              </FormDescription>
              <FormMessage />
            </FormItem>
          )}
        />

        {/* Description Field */}
        <FormField
          control={form.control}
          name="description"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Description</FormLabel>
              <FormControl>
                <Textarea
                  placeholder="Add a brief description of this course..."
                  className="min-h-[80px]"
                  {...field}
                  disabled={isLoading}
                />
              </FormControl>
              <FormDescription>
                Optional: Provide additional context about this course
              </FormDescription>
              <FormMessage />
            </FormItem>
          )}
        />

        {/* Form Actions */}
        <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          {onCancel && (
            <Button
              type="button"
              variant="outline"
              onClick={onCancel}
              disabled={isLoading}
            >
              Cancel
            </Button>
          )}
          <Button type="submit" disabled={isLoading}>
            {isLoading ? (
              <>Saving...</>
            ) : isEditMode ? (
              'Update Course'
            ) : (
              'Create Course'
            )}
          </Button>
        </div>
      </form>
    </Form>
  )
}
