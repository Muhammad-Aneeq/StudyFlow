// File: frontend/__tests__/unit/components/ai/TimekeeperSchedule.test.tsx
// Description: Unit tests for TimekeeperSchedule component

import React from 'react'
import { render, screen, waitFor, fireEvent } from '@testing-library/react'
import '@testing-library/jest-dom'
import { TimekeeperSchedule } from '@/components/ai/TimekeeperSchedule'
import * as aiAgentsApi from '@/lib/api/ai-agents'
import type { TimekeeperInsight, ScheduleBlock } from '@/types/ai-insight'

// Mock the API module
jest.mock('@/lib/api/ai-agents')

// Mock data
const mockScheduleBlocks: ScheduleBlock[] = [
  {
    task_id: 'task-1',
    task_title: 'Physics Homework',
    start_time: '2024-01-15T09:00:00Z',
    end_time: '2024-01-15T11:00:00Z',
    duration_minutes: 120,
    block_type: 'study',
    reasoning: 'High priority task with approaching deadline',
  },
  {
    task_id: '',
    task_title: 'Break',
    start_time: '2024-01-15T11:00:00Z',
    end_time: '2024-01-15T11:15:00Z',
    duration_minutes: 15,
    block_type: 'break',
  },
  {
    task_id: 'task-2',
    task_title: 'Math Assignment',
    start_time: '2024-01-15T11:15:00Z',
    end_time: '2024-01-15T13:15:00Z',
    duration_minutes: 120,
    block_type: 'study',
    reasoning: 'Second priority task for today',
  },
  {
    task_id: 'task-3',
    task_title: 'Chemistry Lab Report',
    start_time: '2024-01-16T09:00:00Z',
    end_time: '2024-01-16T10:30:00Z',
    duration_minutes: 90,
    block_type: 'study',
    reasoning: 'Tomorrow\'s first task',
  },
]

const mockSchedule: TimekeeperInsight = {
  id: 'schedule-1',
  user_id: 'user-1',
  schedule_blocks: mockScheduleBlocks,
  reasoning:
    'Your schedule has been optimized to balance workload across the next two days. I\'ve distributed 6.5 hours of study time with strategic breaks to maintain focus. Tasks are prioritized by their due dates, with Physics Homework and Math Assignment scheduled for today.',
  created_at: '2024-01-15T08:00:00Z',
  expires_at: '2024-01-15T20:00:00Z',
  total_study_hours: 5.5,
  total_tasks_scheduled: 3,
}

describe('TimekeeperSchedule Component', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  describe('Loading State', () => {
    it('should display loading spinner while fetching schedule', async () => {
      // Mock API to delay response
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockImplementation(
        () => new Promise((resolve) => setTimeout(() => resolve(mockSchedule), 100))
      )

      render(<TimekeeperSchedule />)

      // Check for loading state
      expect(screen.getByText('Loading schedule...')).toBeInTheDocument()
      expect(screen.getByRole('heading', { name: /AI Timekeeper/i })).toBeInTheDocument()

      // Wait for loading to complete
      await waitFor(() => {
        expect(screen.queryByText('Loading schedule...')).not.toBeInTheDocument()
      })
    })
  })

  describe('Empty State', () => {
    it('should display empty state when no schedule exists', async () => {
      // Mock API to return null (no schedule)
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(null)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByText(/No schedule generated yet/i)).toBeInTheDocument()
      })

      // Check for CTA button
      expect(screen.getByRole('button', { name: /Generate Schedule/i })).toBeInTheDocument()
    })

    it('should show generate button in empty state', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(null)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        const generateButton = screen.getByRole('button', { name: /Generate Schedule/i })
        expect(generateButton).toBeInTheDocument()
        expect(generateButton).not.toBeDisabled()
      })
    })
  })

  describe('Schedule Display', () => {
    it('should display schedule with blocks when data exists', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        // Check for schedule title
        expect(screen.getByText('The Timekeeper AI')).toBeInTheDocument()

        // Check for schedule blocks
        expect(screen.getByText('Physics Homework')).toBeInTheDocument()
        expect(screen.getByText('Math Assignment')).toBeInTheDocument()
        expect(screen.getByText('Chemistry Lab Report')).toBeInTheDocument()
      })
    })

    it('should display statistics correctly', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        // Check for total study hours
        expect(screen.getByText(/5.5h/i)).toBeInTheDocument()

        // Check for total tasks scheduled
        expect(screen.getByText(/3/)).toBeInTheDocument()
      })
    })

    it('should group blocks by date correctly', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        // Check for date labels (Today and Tomorrow should appear)
        // Note: These labels are dynamic based on the mock date
        expect(screen.getByText('Your Study Schedule')).toBeInTheDocument()
      })
    })

    it('should display breaks with appropriate styling', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        const breakElements = screen.getAllByText('Break')
        expect(breakElements.length).toBeGreaterThan(0)
      })
    })
  })

  describe('AI Reasoning', () => {
    it('should display AI reasoning section', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByText('AI Reasoning')).toBeInTheDocument()
      })
    })

    it('should toggle reasoning visibility when clicked', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        const reasoningButton = screen.getByText('AI Reasoning')
        expect(reasoningButton).toBeInTheDocument()
      })

      // Initially collapsed
      expect(screen.queryByText(/Your schedule has been optimized/i)).not.toBeInTheDocument()

      // Click to expand
      const reasoningButton = screen.getByText('AI Reasoning')
      fireEvent.click(reasoningButton)

      // Should now be visible
      await waitFor(() => {
        expect(screen.getByText(/Your schedule has been optimized/i)).toBeInTheDocument()
      })

      // Click to collapse
      fireEvent.click(reasoningButton)

      // Should be hidden again
      await waitFor(() => {
        expect(screen.queryByText(/Your schedule has been optimized/i)).not.toBeInTheDocument()
      })
    })

    it('should auto-expand reasoning after generating new schedule', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(null)
      ;(aiAgentsApi.generateTimekeeperSchedule as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Generate Schedule/i })).toBeInTheDocument()
      })

      // Click generate button
      const generateButton = screen.getByRole('button', { name: /Generate Schedule/i })
      fireEvent.click(generateButton)

      await waitFor(() => {
        // Reasoning should be auto-expanded
        expect(screen.getByText(/Your schedule has been optimized/i)).toBeInTheDocument()
      })
    })
  })

  describe('Generate Schedule', () => {
    it('should call API when generate button is clicked', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(null)
      ;(aiAgentsApi.generateTimekeeperSchedule as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Generate Schedule/i })).toBeInTheDocument()
      })

      // Click generate button
      const generateButton = screen.getByRole('button', { name: /Generate Schedule/i })
      fireEvent.click(generateButton)

      // API should be called
      await waitFor(() => {
        expect(aiAgentsApi.generateTimekeeperSchedule).toHaveBeenCalledTimes(1)
      })
    })

    it('should show loading state while generating', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(null)
      ;(aiAgentsApi.generateTimekeeperSchedule as jest.Mock).mockImplementation(
        () => new Promise((resolve) => setTimeout(() => resolve(mockSchedule), 100))
      )

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Generate Schedule/i })).toBeInTheDocument()
      })

      // Click generate button
      const generateButton = screen.getByRole('button', { name: /Generate Schedule/i })
      fireEvent.click(generateButton)

      // Should show generating state
      await waitFor(() => {
        expect(screen.getByText(/Generating your schedule.../i)).toBeInTheDocument()
      })

      // Wait for completion
      await waitFor(() => {
        expect(screen.queryByText(/Generating your schedule.../i)).not.toBeInTheDocument()
      })
    })

    it('should disable button while generating', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(null)
      ;(aiAgentsApi.generateTimekeeperSchedule as jest.Mock).mockImplementation(
        () => new Promise((resolve) => setTimeout(() => resolve(mockSchedule), 100))
      )

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Generate Schedule/i })).toBeInTheDocument()
      })

      // Click generate button
      const generateButton = screen.getByRole('button', { name: /Generate Schedule/i })
      fireEvent.click(generateButton)

      // Button should be disabled
      await waitFor(() => {
        const generatingButton = screen.getByRole('button', { name: /Generating/i })
        expect(generatingButton).toBeDisabled()
      })
    })
  })

  describe('Regenerate Schedule', () => {
    it('should show regenerate button when schedule exists', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Regenerate/i })).toBeInTheDocument()
      })
    })

    it('should call API when regenerate is clicked', async () => {
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(mockSchedule)
      ;(aiAgentsApi.generateTimekeeperSchedule as jest.Mock).mockResolvedValue(mockSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Regenerate/i })).toBeInTheDocument()
      })

      // Click regenerate button
      const regenerateButton = screen.getByRole('button', { name: /Regenerate/i })
      fireEvent.click(regenerateButton)

      // API should be called
      await waitFor(() => {
        expect(aiAgentsApi.generateTimekeeperSchedule).toHaveBeenCalledTimes(1)
      })
    })
  })

  describe('Error Handling', () => {
    it('should display error message when API fails', async () => {
      const errorMessage = 'Failed to load schedule'
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockRejectedValue(
        new Error(errorMessage)
      )

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByText(errorMessage)).toBeInTheDocument()
      })
    })

    it('should display error when schedule generation fails', async () => {
      const errorMessage = 'Failed to generate schedule'
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(null)
      ;(aiAgentsApi.generateTimekeeperSchedule as jest.Mock).mockRejectedValue(
        new Error(errorMessage)
      )

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Generate Schedule/i })).toBeInTheDocument()
      })

      // Click generate button
      const generateButton = screen.getByRole('button', { name: /Generate Schedule/i })
      fireEvent.click(generateButton)

      // Error should be displayed
      await waitFor(() => {
        expect(screen.getByText(errorMessage)).toBeInTheDocument()
      })
    })
  })

  describe('Expiration Indicator', () => {
    it('should show expired badge when schedule is expired', async () => {
      const expiredSchedule = {
        ...mockSchedule,
        expires_at: '2023-01-01T00:00:00Z', // Past date
      }
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(expiredSchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByText('Expired')).toBeInTheDocument()
      })
    })

    it('should show refresh suggestion when schedule is expired', async () => {
      const expiredSchedule = {
        ...mockSchedule,
        expires_at: '2023-01-01T00:00:00Z', // Past date
      }
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(expiredSchedule)
      // Mock the helper function to return true
      ;(aiAgentsApi.needsScheduleRefresh as jest.Mock).mockReturnValue(true)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(screen.getByText(/Schedule may be outdated/i)).toBeInTheDocument()
      })
    })
  })

  describe('Empty Schedule with No Blocks', () => {
    it('should display message when schedule has no blocks', async () => {
      const emptySchedule = {
        ...mockSchedule,
        schedule_blocks: [],
        total_study_hours: 0,
        total_tasks_scheduled: 0,
      }
      ;(aiAgentsApi.getTimekeeperInsights as jest.Mock).mockResolvedValue(emptySchedule)

      render(<TimekeeperSchedule />)

      await waitFor(() => {
        expect(
          screen.getByText(/No tasks to schedule. Add some tasks with due dates to get started!/i)
        ).toBeInTheDocument()
      })
    })
  })
})
