// File: frontend/__tests__/unit/components/activity/ActivityEntry.test.tsx
// Description: Unit tests for ActivityEntry component

import React from 'react'
import { render, screen, fireEvent } from '@testing-library/react'
import '@testing-library/jest-dom'
import { ActivityEntry } from '@/components/activity/ActivityEntry'
import type { ActivityEntry as ActivityEntryType } from '@/types/activity'

// Mock useRouter from next/navigation
const mockPush = jest.fn()
jest.mock('next/navigation', () => ({
  useRouter: () => ({
    push: mockPush,
  }),
}))

// Mock date for consistent testing
const MOCK_NOW = new Date('2024-01-15T15:30:00Z')

beforeAll(() => {
  jest.useFakeTimers()
  jest.setSystemTime(MOCK_NOW)
})

afterAll(() => {
  jest.useRealTimers()
})

describe('ActivityEntry Component', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  describe('Task Created Event', () => {
    const entry: ActivityEntryType = {
      id: 'activity-1',
      user_id: 'user-1',
      task_id: 'task-1',
      event_type: 'task_created',
      description: 'Created task: Physics Homework',
      metadata: {
        task_title: 'Physics Homework',
        priority: 'high',
        due_date: '2024-01-16T23:59:59Z',
      },
      created_at: '2024-01-15T15:00:00Z', // 30 minutes ago
    }

    it('should render task created entry with correct icon color', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText('Created task:')).toBeInTheDocument()
      expect(screen.getByText('Physics Homework')).toBeInTheDocument()

      // Check for green color (task_created uses green)
      const iconContainer = screen.getByText('Physics Homework').closest('div')?.parentElement
      expect(iconContainer?.querySelector('[class*="bg-green"]')).toBeInTheDocument()
    })

    it('should display metadata (priority and due date)', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/high priority/i)).toBeInTheDocument()
      expect(screen.getByText(/Due tomorrow/i)).toBeInTheDocument()
    })

    it('should be clickable and navigate to task', () => {
      render(<ActivityEntry entry={entry} />)

      const entryElement = screen.getByRole('button')
      fireEvent.click(entryElement)

      expect(mockPush).toHaveBeenCalledWith('/dashboard/tasks?id=task-1')
    })

    it('should handle keyboard navigation (Enter key)', () => {
      render(<ActivityEntry entry={entry} />)

      const entryElement = screen.getByRole('button')
      fireEvent.keyDown(entryElement, { key: 'Enter' })

      expect(mockPush).toHaveBeenCalledWith('/dashboard/tasks?id=task-1')
    })

    it('should handle keyboard navigation (Space key)', () => {
      render(<ActivityEntry entry={entry} />)

      const entryElement = screen.getByRole('button')
      fireEvent.keyDown(entryElement, { key: ' ' })

      expect(mockPush).toHaveBeenCalledWith('/dashboard/tasks?id=task-1')
    })
  })

  describe('Task Completed Event', () => {
    const entry: ActivityEntryType = {
      id: 'activity-2',
      user_id: 'user-1',
      task_id: 'task-2',
      event_type: 'task_completed',
      description: 'Completed task: Math Assignment',
      metadata: {
        task_title: 'Math Assignment',
        priority: 'medium',
      },
      created_at: '2024-01-15T12:00:00Z', // 3.5 hours ago
    }

    it('should render task completed entry with correct styling', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText('Completed task:')).toBeInTheDocument()
      expect(screen.getByText('Math Assignment')).toBeInTheDocument()
    })

    it('should display relative timestamp (hours ago)', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/3 hours ago/i)).toBeInTheDocument()
    })
  })

  describe('Task Deleted Event', () => {
    const entry: ActivityEntryType = {
      id: 'activity-3',
      user_id: 'user-1',
      task_id: 'task-3',
      event_type: 'task_deleted',
      description: 'Deleted task: Old Assignment',
      metadata: {
        task_title: 'Old Assignment',
      },
      created_at: '2024-01-15T15:29:00Z', // 1 minute ago
    }

    it('should render task deleted entry with red color', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText('Deleted task:')).toBeInTheDocument()
      expect(screen.getByText('Old Assignment')).toBeInTheDocument()

      // Check for red color (task_deleted uses red)
      const iconContainer = screen.getByText('Old Assignment').closest('div')?.parentElement
      expect(iconContainer?.querySelector('[class*="bg-red"]')).toBeInTheDocument()
    })

    it('should NOT be clickable (deleted task)', () => {
      render(<ActivityEntry entry={entry} />)

      // Should not have role="button" for deleted tasks
      expect(screen.queryByRole('button')).not.toBeInTheDocument()
    })
  })

  describe('AI Strategist Analysis Event', () => {
    const entry: ActivityEntryType = {
      id: 'activity-4',
      user_id: 'user-1',
      event_type: 'strategist_analysis',
      description: 'AI Strategist analyzed your tasks',
      metadata: {
        tasks_analyzed: 5,
        confidence_score: 0.87,
      },
      created_at: '2024-01-14T10:00:00Z', // Yesterday
    }

    it('should render AI strategist entry with purple color', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/AI Strategist analyzed your tasks/i)).toBeInTheDocument()

      // Check for purple color (strategist_analysis uses purple)
      const container = screen.getByText(/AI Strategist/i).closest('div')?.parentElement
      expect(container?.querySelector('[class*="bg-purple"]')).toBeInTheDocument()
    })

    it('should display AI metadata (tasks analyzed, confidence)', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/5 tasks analyzed/i)).toBeInTheDocument()
      expect(screen.getByText(/87% confidence/i)).toBeInTheDocument()
    })

    it('should NOT be clickable (no task_id)', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.queryByRole('button')).not.toBeInTheDocument()
    })

    it('should display relative date for yesterday', () => {
      render(<ActivityEntry entry={entry} />)

      // Should show "Yesterday at HH:MM AM/PM"
      expect(screen.getByText(/Yesterday at/i)).toBeInTheDocument()
    })
  })

  describe('AI Timekeeper Schedule Event', () => {
    const entry: ActivityEntryType = {
      id: 'activity-5',
      user_id: 'user-1',
      event_type: 'timekeeper_schedule',
      description: 'AI Timekeeper created your study schedule',
      metadata: {
        blocks_scheduled: 3,
        total_study_hours: 6,
      },
      created_at: '2024-01-13T09:00:00Z', // This week
    }

    it('should render AI timekeeper entry with blue color', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/AI Timekeeper created your study schedule/i)).toBeInTheDocument()

      // Check for blue color (timekeeper_schedule uses blue)
      const container = screen.getByText(/AI Timekeeper/i).closest('div')?.parentElement
      expect(container?.querySelector('[class*="bg-blue"]')).toBeInTheDocument()
    })

    it('should display schedule metadata (blocks, hours)', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/3 blocks/i)).toBeInTheDocument()
      expect(screen.getByText(/6h total/i)).toBeInTheDocument()
    })
  })

  describe('Deadline Reminder Event', () => {
    const entry: ActivityEntryType = {
      id: 'activity-6',
      user_id: 'user-1',
      task_id: 'task-4',
      event_type: 'deadline_reminder',
      description: 'Reminder: Biology Exam deadline approaching',
      metadata: {
        task_title: 'Biology Exam',
        hours_until_due: 24,
      },
      created_at: '2024-01-15T15:20:00Z', // 10 minutes ago
    }

    it('should render deadline reminder with yellow color', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/Biology Exam/i)).toBeInTheDocument()

      // Check for yellow color (deadline_reminder uses yellow)
      const container = screen.getByText(/Biology Exam/i).closest('div')?.parentElement
      expect(container?.querySelector('[class*="bg-yellow"]')).toBeInTheDocument()
    })

    it('should display hours until due', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/24h until deadline/i)).toBeInTheDocument()
    })

    it('should show "Just now" for very recent events', () => {
      const recentEntry: ActivityEntryType = {
        ...entry,
        created_at: new Date(MOCK_NOW.getTime() - 30000).toISOString(), // 30 seconds ago
      }

      render(<ActivityEntry entry={recentEntry} />)

      expect(screen.getByText('Just now')).toBeInTheDocument()
    })
  })

  describe('Overdue Alert Event', () => {
    const entry: ActivityEntryType = {
      id: 'activity-7',
      user_id: 'user-1',
      task_id: 'task-5',
      event_type: 'overdue_alert',
      description: 'Task is overdue: Chemistry Lab Report',
      metadata: {
        task_title: 'Chemistry Lab Report',
        days_overdue: 2,
      },
      created_at: '2024-01-05T08:00:00Z', // 10 days ago
    }

    it('should render overdue alert with red color', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/Chemistry Lab Report/i)).toBeInTheDocument()

      // Check for red color (overdue_alert uses red)
      const container = screen.getByText(/Chemistry Lab Report/i).closest('div')?.parentElement
      expect(container?.querySelector('[class*="bg-red"]')).toBeInTheDocument()
    })

    it('should display days overdue', () => {
      render(<ActivityEntry entry={entry} />)

      expect(screen.getByText(/2 days overdue/i)).toBeInTheDocument()
    })

    it('should display older date in formatted style', () => {
      render(<ActivityEntry entry={entry} />)

      // Should show "Jan 5, 2024" format for older dates
      expect(screen.getByText(/Jan 5, 2024/i)).toBeInTheDocument()
    })
  })

  describe('Task Title Highlighting', () => {
    const entry: ActivityEntryType = {
      id: 'activity-8',
      user_id: 'user-1',
      task_id: 'task-6',
      event_type: 'task_updated',
      description: 'Updated task: Important Project',
      metadata: {
        task_title: 'Important Project',
      },
      created_at: '2024-01-15T15:00:00Z',
    }

    it('should bold task title in description', () => {
      render(<ActivityEntry entry={entry} />)

      const taskTitle = screen.getByText('Important Project')
      expect(taskTitle).toHaveClass('font-semibold')
    })
  })

  describe('Accessibility', () => {
    const clickableEntry: ActivityEntryType = {
      id: 'activity-9',
      user_id: 'user-1',
      task_id: 'task-7',
      event_type: 'task_created',
      description: 'Created task: Test Task',
      metadata: {},
      created_at: '2024-01-15T15:00:00Z',
    }

    it('should have proper ARIA role for clickable entries', () => {
      render(<ActivityEntry entry={clickableEntry} />)

      expect(screen.getByRole('button')).toBeInTheDocument()
    })

    it('should be keyboard accessible (tabIndex)', () => {
      render(<ActivityEntry entry={clickableEntry} />)

      const entryElement = screen.getByRole('button')
      expect(entryElement).toHaveAttribute('tabIndex', '0')
    })

    it('should not have button role for non-clickable entries', () => {
      const nonClickableEntry: ActivityEntryType = {
        ...clickableEntry,
        task_id: null,
      }

      render(<ActivityEntry entry={nonClickableEntry} />)

      expect(screen.queryByRole('button')).not.toBeInTheDocument()
    })
  })

  describe('Tooltip', () => {
    const entry: ActivityEntryType = {
      id: 'activity-10',
      user_id: 'user-1',
      task_id: 'task-8',
      event_type: 'task_created',
      description: 'Created task: Tooltip Test',
      metadata: {
        priority: 'high',
        due_date: '2024-01-16T23:59:59Z',
      },
      created_at: '2024-01-15T15:00:00Z',
    }

    it('should render tooltip trigger', () => {
      const { container } = render(<ActivityEntry entry={entry} />)

      // Tooltip provider should be present
      expect(container.querySelector('[role="button"]')).toBeInTheDocument()
    })
  })

  describe('Custom className', () => {
    const entry: ActivityEntryType = {
      id: 'activity-11',
      user_id: 'user-1',
      event_type: 'strategist_analysis',
      description: 'Test entry',
      metadata: {},
      created_at: '2024-01-15T15:00:00Z',
    }

    it('should apply custom className', () => {
      const { container } = render(<ActivityEntry entry={entry} className="custom-class" />)

      expect(container.querySelector('.custom-class')).toBeInTheDocument()
    })
  })
})
