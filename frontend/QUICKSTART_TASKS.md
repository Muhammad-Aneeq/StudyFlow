# Quick Start Guide - Task Management

## Get Started in 3 Minutes

### 1. Install Dependencies (if not already done)

```bash
cd frontend
npm install
```

### 2. Start Development Server

```bash
# Terminal 1: Start frontend
npm run dev

# Terminal 2: Start backend (from backend directory)
cd ../backend
uvicorn app.main:app --reload
```

Frontend: http://localhost:3000
Backend API: http://localhost:8000

### 3. Navigate to Tasks Page

Open your browser and go to:
- **Tasks Page**: http://localhost:3000/tasks
- **Courses Page**: http://localhost:3000/courses

## First Time Setup

### Create Your First Course

1. Go to http://localhost:3000/courses
2. Click "Create Course" button
3. Fill in:
   - Name: "Computer Science 101"
   - Color: Pick from palette or enter hex
   - Description: (optional)
4. Click "Create Course"

### Create Your First Task

1. Go to http://localhost:3000/tasks
2. Click "Create Task" button
3. Fill in:
   - Title: "Complete Assignment 1"
   - Description: "Finish chapters 1-3"
   - Course: Select "Computer Science 101"
   - Due Date: Pick a date
   - Priority: High/Medium/Low
   - Estimated Time: 120 (minutes)
4. Click "Create Task"

## Features to Try

### Task Operations
- **Mark Complete**: Click checkbox on task card
- **Edit Task**: Click "Edit" button on task card
- **Delete Task**: Click trash icon, confirm deletion
- **View Details**: All info displayed on task card

### Course Operations
- **Edit Course**: Click "Edit" button on course card
- **Change Color**: Pick new color from palette
- **Delete Course**: Click trash icon
  - Empty course: Deletes immediately
  - Course with tasks: Shows warning, option to cascade delete

## Component Usage

### Import and Use TaskForm

```typescript
'use client'

import { TaskForm } from '@/components/tasks/TaskForm'
import { useState } from 'react'
import type { TaskFormInput } from '@/lib/validation/task-validation'

export function MyComponent() {
  const [courses, setCourses] = useState([])

  const handleSubmit = async (data: TaskFormInput) => {
    console.log('Form data:', data)
    // Transform and submit to API
  }

  return (
    <TaskForm
      courses={courses}
      onSubmit={handleSubmit}
      isLoading={false}
    />
  )
}
```

### Import and Use TaskList

```typescript
import { TaskList } from '@/components/tasks/TaskList'
import { getTasks, getCourses } from '@/lib/api'

export default async function Page() {
  const { data: tasks } = await getTasks()
  const { data: courses } = await getCourses()

  return (
    <TaskList
      tasks={tasks}
      courses={courses}
      groupByCourse={true}
    />
  )
}
```

### Import and Use API Functions

```typescript
import {
  getTasks,
  createTask,
  updateTask,
  deleteTask,
  completeTask,
  toggleTaskCompletion,
} from '@/lib/api/tasks'

import {
  getCourses,
  createCourse,
  updateCourse,
  deleteCourse,
} from '@/lib/api/courses'

// Example: Create a task
const newTask = await createTask({
  title: 'Study for exam',
  course_id: 'course_123',
  due_date: '2025-12-20T23:59:59Z',
  priority: 'high',
  estimated_time_minutes: 180,
})

// Example: Toggle completion
const task = { ...existingTask }
const updated = await toggleTaskCompletion(task)
```

## Validation Schemas

### Task Form Validation

```typescript
import { taskFormSchema, transformTaskFormToCreate } from '@/lib/validation/task-validation'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'

const form = useForm({
  resolver: zodResolver(taskFormSchema),
  defaultValues: {
    title: '',
    priority: 'medium',
    estimated_time_minutes: 60,
    // ...
  },
})

// On submit, transform Date to ISO string
const handleSubmit = (data: TaskFormInput) => {
  const apiData = transformTaskFormToCreate(data)
  await createTask(apiData)
}
```

### Course Form Validation

```typescript
import { courseFormSchema } from '@/lib/validation/course-validation'

const form = useForm({
  resolver: zodResolver(courseFormSchema),
  defaultValues: {
    name: '',
    color: '#FF6B6B',
    description: '',
  },
})
```

## TypeScript Types

### Task Types

```typescript
import type {
  Task,
  TaskCreate,
  TaskUpdate,
  TaskPriority,
  TaskListResponse,
  TaskQueryParams,
} from '@/types/task'

const task: Task = { /* ... */ }
const createData: TaskCreate = { /* ... */ }
const priority: TaskPriority = 'high'
```

### Course Types

```typescript
import type {
  Course,
  CourseCreate,
  CourseUpdate,
  CourseWithStats,
} from '@/types/course'

const course: Course = { /* ... */ }
const createData: CourseCreate = { /* ... */ }
```

## Common Patterns

### Optimistic UI Update

```typescript
const handleCreateTask = async (data: TaskFormInput) => {
  // Transform form data
  const taskData = transformTaskFormToCreate(data)

  // Optimistically add to UI
  const tempTask = { ...taskData, id: 'temp', /* ... */ }
  setTasks([tempTask, ...tasks])

  try {
    // Create on server
    const newTask = await createTask(taskData)

    // Replace temp with real task
    setTasks(tasks => tasks.map(t =>
      t.id === 'temp' ? newTask : t
    ))
  } catch (error) {
    // Rollback on error
    setTasks(tasks => tasks.filter(t => t.id !== 'temp'))
    showError(error.message)
  }
}
```

### Loading State

```typescript
const [isLoading, setIsLoading] = useState(false)

const handleSubmit = async (data) => {
  setIsLoading(true)
  try {
    await createTask(data)
  } finally {
    setIsLoading(false)
  }
}

return <TaskForm isLoading={isLoading} />
```

### Error Handling

```typescript
const [error, setError] = useState<string | null>(null)

try {
  await createTask(data)
} catch (err) {
  const message = err instanceof Error ? err.message : 'Unknown error'
  setError(message)
}

// Display error
{error && (
  <div className="bg-destructive/10 text-destructive p-4 rounded">
    {error}
  </div>
)}
```

## Styling Guidelines

### Tailwind Classes Used

- Layout: `flex`, `grid`, `space-y-*`, `gap-*`
- Responsive: `sm:`, `lg:`, `md:`
- Colors: `bg-*`, `text-*`, `border-*`
- Effects: `hover:`, `focus:`, `transition-*`
- Sizing: `w-*`, `h-*`, `max-w-*`, `min-h-*`

### Custom Styles

```typescript
// Course color indicator
<div
  className="h-4 w-4 rounded-full"
  style={{ backgroundColor: course.color }}
/>

// Priority badge
<Badge variant={priority === 'high' ? 'destructive' : 'default'}>
  {priority}
</Badge>
```

## Keyboard Shortcuts

- **Escape**: Close dialogs
- **Tab**: Navigate form fields
- **Enter**: Submit forms
- **Space**: Toggle checkboxes

## Mobile Optimization

All components are mobile-optimized:
- Touch-friendly button sizes (min 44x44px)
- Responsive grids (1/2/3 columns)
- Stacked layouts on small screens
- Scrollable dialog content
- No horizontal scroll required

## Debugging Tips

### Check API Connection

```typescript
// Test API connection
import { getTasks } from '@/lib/api/tasks'

useEffect(() => {
  getTasks()
    .then(data => console.log('API working:', data))
    .catch(err => console.error('API error:', err))
}, [])
```

### View Network Requests

Open DevTools → Network tab → Filter by "api"
- Check request/response
- Verify authentication cookies
- Check status codes

### Common Issues

1. **401 Unauthorized**: Login required, check auth cookies
2. **404 Not Found**: Backend not running or wrong URL
3. **422 Validation Error**: Check request payload matches schema
4. **CORS Error**: Backend CORS settings incorrect

## Performance Tips

- Use React Query for caching (future enhancement)
- Implement pagination for large lists
- Debounce search/filter inputs
- Lazy load images/attachments
- Memoize expensive calculations

## Need Help?

- Check implementation docs: `IMPLEMENTATION_COMPLETE.md`
- Review component code: `components/tasks/`, `components/courses/`
- Check API contracts: `specs/002-web-platform-migration/contracts/`
- Review backend API docs: `backend/IMPLEMENTATION_SUMMARY.md`

## Next Steps

1. Test all CRUD operations
2. Add filtering/sorting UI
3. Write automated tests
4. Implement search functionality
5. Add bulk operations
6. Enhance error messages
7. Add loading skeletons
8. Implement toast notifications

Enjoy building with StudyFlow!
