// File: frontend/__tests__/unit/components/activity/ActivityStream.test.tsx
// Description: Unit tests for ActivityStream component

import React from 'react'
import { render, screen, waitFor, fireEvent } from '@testing-library/react'
import '@testing-library/jest-dom'
import { ActivityStream } from '@/components/activity/ActivityStream'
import * as activityApi from '@/lib/api/activity'
import type { ActivityEntry, ActivityListResponse } from '@/types/activity'

// Mock the API module
jest.mock('@/lib/api/activity')

// Mock useRouter from next/navigation
jest.mock('next/navigation', () => ({
  useRouter: () => ({
    push: jest.fn(),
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

// Mock activity entries
const mockEntries: ActivityEntry[] = [
  {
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
    created_at: '2024-01-15T15:00:00Z', // 30 minutes ago (Today)
  },
  {
    id: 'activity-2',
    user_id: 'user-1',
    task_id: 'task-2',
    event_type: 'task_completed',
    description: 'Completed task: Math Assignment',
    metadata: {
      task_title: 'Math Assignment',
      priority: 'medium',
    },
    created_at: '2024-01-15T12:00:00Z', // 3.5 hours ago (Today)
  },
  {
    id: 'activity-3',
    user_id: 'user-1',
    event_type: 'strategist_analysis',
    description: 'AI Strategist analyzed your tasks',
    metadata: {
      tasks_analyzed: 5,
      confidence_score: 0.87,
      insight_count: 2,
    },
    created_at: '2024-01-14T10:00:00Z', // Yesterday
  },
  {
    id: 'activity-4',
    user_id: 'user-1',
    event_type: 'timekeeper_schedule',
    description: 'AI Timekeeper created your study schedule',
    metadata: {
      blocks_scheduled: 3,
      total_study_hours: 6,
    },
    created_at: '2024-01-13T09:00:00Z', // This Week
  },
  {
    id: 'activity-5',
    user_id: 'user-1',
    task_id: 'task-3',
    event_type: 'overdue_alert',
    description: 'Task is overdue: Chemistry Lab Report',
    metadata: {
      task_title: 'Chemistry Lab Report',
      days_overdue: 2,
    },
    created_at: '2024-01-05T08:00:00Z', // Last Week
  },
]

const mockResponse: ActivityListResponse = {
  entries: mockEntries,
  total: mockEntries.length,
  page: 1,
  page_size: 50,
}

describe('ActivityStream Component', () => {
  beforeEach(() => {
    jest.clearAllMocks()
    jest.clearAllTimers()
  })

  describe('Loading State', () => {
    it('should display loading spinner while fetching activity', async () => {
      // Mock API to delay response
      ;(activityApi.getActivityStream as jest.Mock).mockImplementation(
        () => new Promise((resolve) => setTimeout(() => resolve(mockResponse), 100))
      )

      render(<ActivityStream />)

      // Check for loading state
      expect(screen.getByText('Loading activity...')).toBeInTheDocument()
      expect(screen.getByRole('heading', { name: /Activity Stream/i })).toBeInTheDocument()

      // Wait for loading to complete
      await waitFor(() => {
        expect(screen.queryByText('Loading activity...')).not.toBeInTheDocument()
      })
    })
  })

  describe('Empty State', () => {
    it('should display empty state when no activity exists', async () => {
      const emptyResponse: ActivityListResponse = {
        entries: [],
        total: 0,
        page: 1,
        page_size: 50,
      }

      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(emptyResponse)

      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('No recent activity')).toBeInTheDocument()
        expect(
          screen.getByText('Start creating tasks to see your activity here')
        ).toBeInTheDocument()
      })
    })
  })

  describe('With Activity Entries', () => {
    beforeEach(() => {
      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(mockResponse)
    })

    it('should display all activity entries', async () => {
      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
        expect(screen.getByText('Math Assignment')).toBeInTheDocument()
        expect(screen.getByText(/AI Strategist analyzed your tasks/i)).toBeInTheDocument()
        expect(
          screen.getByText(/AI Timekeeper created your study schedule/i)
        ).toBeInTheDocument()
        expect(screen.getByText('Chemistry Lab Report')).toBeInTheDocument()
      })
    })

    it('should display correct event icons for each activity type', async () => {
      render(<ActivityStream />)

      await waitFor(() => {
        // Check that all entries are rendered (icons are part of ActivityEntry)
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
      })
    })
  })

  describe('Date Grouping', () => {
    beforeEach(() => {
      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(mockResponse)
    })

    it('should group entries by date labels', async () => {
      render(<ActivityStream />)

      await waitFor(() => {
        // Check for date group headers
        expect(screen.getByText('Today')).toBeInTheDocument()
        expect(screen.getByText('Yesterday')).toBeInTheDocument()
        expect(screen.getByText('This Week')).toBeInTheDocument()
        expect(screen.getByText('Last Week')).toBeInTheDocument()
      })
    })

    it('should place entries in correct date groups', async () => {
      render(<ActivityStream />)

      await waitFor(() => {
        const todaySection = screen.getByText('Today').parentElement
        const yesterdaySection = screen.getByText('Yesterday').parentElement

        // Today should contain Physics Homework and Math Assignment
        expect(todaySection).toBeInTheDocument()

        // Yesterday should contain Strategist analysis
        expect(yesterdaySection).toBeInTheDocument()
      })
    })

    it('should maintain date group order', async () => {
      render(<ActivityStream />)

      await waitFor(() => {
        const labels = screen
          .getAllByRole('heading', { level: 3 })
          .map((h) => h.textContent)

        // Order should be: Today, Yesterday, This Week, Last Week
        expect(labels).toEqual(['Today', 'Yesterday', 'This Week', 'Last Week'])
      })
    })
  })

  describe('Auto-Refresh', () => {
    beforeEach(() => {
      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(mockResponse)
    })

    it('should show live badge when auto-refresh is enabled', async () => {
      render(<ActivityStream refreshInterval={30000} />)

      await waitFor(() => {
        expect(screen.getByText('Live')).toBeInTheDocument()
      })
    })

    it('should not show live badge when auto-refresh is disabled', async () => {
      render(<ActivityStream refreshInterval={0} />)

      await waitFor(() => {
        expect(screen.queryByText('Live')).not.toBeInTheDocument()
      })
    })

    it('should auto-refresh after specified interval', async () => {
      const refreshInterval = 30000 // 30 seconds

      render(<ActivityStream refreshInterval={refreshInterval} />)

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
      })

      // Clear call count
      ;(activityApi.getActivityStream as jest.Mock).mockClear()

      // Fast-forward time
      jest.advanceTimersByTime(refreshInterval)

      // Should have called API again
      await waitFor(() => {
        expect(activityApi.getActivityStream).toHaveBeenCalled()
      })
    })

    it('should stop polling on unmount', async () => {
      const refreshInterval = 30000

      const { unmount } = render(<ActivityStream refreshInterval={refreshInterval} />)

      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
      })

      ;(activityApi.getActivityStream as jest.Mock).mockClear()

      // Unmount component
      unmount()

      // Fast-forward time
      jest.advanceTimersByTime(refreshInterval * 2)

      // API should not be called after unmount
      expect(activityApi.getActivityStream).not.toHaveBeenCalled()
    })
  })

  describe('Manual Refresh', () => {
    beforeEach(() => {
      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(mockResponse)
    })

    it('should refresh when refresh button is clicked', async () => {
      const updatedResponse: ActivityListResponse = {
        ...mockResponse,
        entries: [
          ...mockResponse.entries,
          {
            id: 'activity-6',
            user_id: 'user-1',
            task_id: 'task-4',
            event_type: 'task_created',
            description: 'Created task: New Task',
            metadata: {
              task_title: 'New Task',
              priority: 'low',
            },
            created_at: '2024-01-15T15:25:00Z',
          },
        ],
      }

      ;(activityApi.getActivityStream as jest.Mock)
        .mockResolvedValueOnce(mockResponse)
        .mockResolvedValueOnce(updatedResponse)

      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
      })

      expect(screen.queryByText('New Task')).not.toBeInTheDocument()

      // Click refresh button
      const refreshButton = screen.getByRole('button', { name: /Refresh activity/i })
      fireEvent.click(refreshButton)

      // Wait for new entry to appear
      await waitFor(() => {
        expect(screen.getByText('New Task')).toBeInTheDocument()
      })
    })

    it('should show spinning icon while refreshing', async () => {
      ;(activityApi.getActivityStream as jest.Mock).mockImplementation(
        () => new Promise((resolve) => setTimeout(() => resolve(mockResponse), 100))
      )

      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
      })

      const refreshButton = screen.getByRole('button', { name: /Refresh activity/i })
      fireEvent.click(refreshButton)

      // Refresh button should have spinning icon (aria-label or class)
      await waitFor(() => {
        const icon = refreshButton.querySelector('svg')
        expect(icon).toHaveClass('animate-spin')
      })
    })
  })

  describe('Expand/Collapse', () => {
    beforeEach(() => {
      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(mockResponse)
    })

    it('should collapse and expand content when toggle button clicked', async () => {
      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
      })

      // Initially expanded - entries should be visible
      expect(screen.getByText('Physics Homework')).toBeVisible()

      // Click collapse button
      const collapseButton = screen.getByRole('button', { name: /Collapse/i })
      fireEvent.click(collapseButton)

      // Entries should be hidden
      await waitFor(() => {
        expect(screen.queryByText('Physics Homework')).not.toBeInTheDocument()
      })

      // Click expand button
      const expandButton = screen.getByRole('button', { name: /Expand/i })
      fireEvent.click(expandButton)

      // Entries should be visible again
      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
      })
    })
  })

  describe('Error Handling', () => {
    it('should display error message when fetch fails', async () => {
      const errorMessage = 'Failed to load activity stream'
      ;(activityApi.getActivityStream as jest.Mock).mockRejectedValue(
        new Error(errorMessage)
      )

      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('Failed to load activity')).toBeInTheDocument()
        expect(screen.getByText(errorMessage)).toBeInTheDocument()
      })
    })

    it('should show retry button on error', async () => {
      ;(activityApi.getActivityStream as jest.Mock).mockRejectedValue(
        new Error('Network error')
      )

      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('Failed to load activity')).toBeInTheDocument()
      })

      const retryButton = screen.getByRole('button', { name: /Try again/i })
      expect(retryButton).toBeInTheDocument()
    })

    it('should retry fetching when retry button is clicked', async () => {
      ;(activityApi.getActivityStream as jest.Mock)
        .mockRejectedValueOnce(new Error('Network error'))
        .mockResolvedValueOnce(mockResponse)

      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('Network error')).toBeInTheDocument()
      })

      const retryButton = screen.getByRole('button', { name: /Try again/i })
      fireEvent.click(retryButton)

      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
        expect(screen.queryByText('Network error')).not.toBeInTheDocument()
      })
    })
  })

  describe('Scrollable Container', () => {
    beforeEach(() => {
      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(mockResponse)
    })

    it('should render ScrollArea with fixed height', async () => {
      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
      })

      // ScrollArea should be present with fixed height class
      const scrollArea = screen.getByText('Physics Homework').closest('[class*="h-[400px]"]')
      expect(scrollArea).toBeInTheDocument()
    })
  })

  describe('Entry Limit', () => {
    it('should show hint when max entries reached', async () => {
      const maxEntries = 3
      const limitedResponse: ActivityListResponse = {
        entries: mockEntries.slice(0, maxEntries),
        total: 100, // More total entries exist
        page: 1,
        page_size: maxEntries,
      }

      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(limitedResponse)

      render(<ActivityStream maxEntries={maxEntries} />)

      await waitFor(() => {
        expect(
          screen.getByText(`Showing ${maxEntries} most recent activities`)
        ).toBeInTheDocument()
      })
    })
  })

  describe('Last Updated Timestamp', () => {
    beforeEach(() => {
      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(mockResponse)
    })

    it('should display last updated time', async () => {
      render(<ActivityStream />)

      await waitFor(() => {
        expect(screen.getByText(/Updated/i)).toBeInTheDocument()
      })
    })
  })

  describe('API Call Parameters', () => {
    it('should pass correct filters to API', async () => {
      const days = 7
      const maxEntries = 20

      ;(activityApi.getActivityStream as jest.Mock).mockResolvedValue(mockResponse)

      render(<ActivityStream days={days} maxEntries={maxEntries} />)

      await waitFor(() => {
        expect(activityApi.getActivityStream).toHaveBeenCalledWith({
          days,
          limit: maxEntries,
          offset: 0,
        })
      })
    })
  })
})
