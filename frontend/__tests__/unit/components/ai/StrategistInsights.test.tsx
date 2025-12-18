// File: frontend/__tests__/unit/components/ai/StrategistInsights.test.tsx
// Description: Unit tests for StrategistInsights component

import React from 'react'
import { render, screen, waitFor, fireEvent } from '@testing-library/react'
import '@testing-library/jest-dom'
import { StrategistInsights } from '@/components/ai/StrategistInsights'
import * as aiAgentsApi from '@/lib/api/ai-agents'
import type { StrategistInsight } from '@/types/ai-insight'

// Mock the API module
jest.mock('@/lib/api/ai-agents')

// Mock data
const mockInsight: StrategistInsight = {
  id: 'insight-1',
  user_id: 'user-1',
  recommendations: [
    {
      task_id: 'task-1',
      task_title: 'Complete Math Homework',
      current_priority: 'low',
      recommended_priority: 'high',
      score: 0.85,
      factors: {
        urgency: 0.9,
        importance: 0.8,
        difficulty: 0.7,
        workload: 0.6,
      },
    },
    {
      task_id: 'task-2',
      task_title: 'Study for Biology Exam',
      current_priority: 'medium',
      recommended_priority: 'high',
      score: 0.92,
      factors: {
        urgency: 0.95,
        importance: 0.9,
        difficulty: 0.85,
        workload: 0.8,
      },
    },
  ],
  reasoning:
    'Based on your upcoming deadlines, I recommend prioritizing tasks with closer due dates. Math homework is due tomorrow and should be moved to high priority. Biology exam is in 2 days and requires significant preparation time.',
  confidence_score: 0.87,
  created_at: '2024-01-15T10:00:00Z',
  expires_at: '2024-01-15T22:00:00Z',
}

describe('StrategistInsights Component', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  describe('Loading State', () => {
    it('should display loading spinner while fetching insights', async () => {
      // Mock API to delay response
      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockImplementation(
        () => new Promise((resolve) => setTimeout(() => resolve(mockInsight), 100))
      )

      render(<StrategistInsights />)

      // Check for loading state
      expect(screen.getByText('Loading insights...')).toBeInTheDocument()
      expect(screen.getByRole('heading', { name: /AI Strategist/i })).toBeInTheDocument()

      // Wait for loading to complete
      await waitFor(() => {
        expect(screen.queryByText('Loading insights...')).not.toBeInTheDocument()
      })
    })
  })

  describe('Empty State', () => {
    it('should display empty state when no insights exist', async () => {
      // Mock API to return null (no insights)
      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(null)

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(/No insights available yet/i)).toBeInTheDocument()
      })

      // Check for analyze button
      const analyzeButton = screen.getByRole('button', { name: /Analyze Now/i })
      expect(analyzeButton).toBeInTheDocument()
      expect(analyzeButton).not.toBeDisabled()
    })

    it('should trigger analysis when Analyze Now button clicked in empty state', async () => {
      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(null)
      ;(aiAgentsApi.triggerStrategistAnalysis as jest.Mock).mockResolvedValue(mockInsight)

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(/No insights available yet/i)).toBeInTheDocument()
      })

      const analyzeButton = screen.getByRole('button', { name: /Analyze Now/i })
      fireEvent.click(analyzeButton)

      // Should show analyzing state
      await waitFor(() => {
        expect(screen.getByText(/Analyzing.../i)).toBeInTheDocument()
      })

      // Verify API was called with force_refresh
      expect(aiAgentsApi.triggerStrategistAnalysis).toHaveBeenCalledWith(true)

      // Wait for insights to load
      await waitFor(() => {
        expect(screen.getByText(mockInsight.reasoning)).toBeInTheDocument()
      })
    })
  })

  describe('With Insights', () => {
    beforeEach(() => {
      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(mockInsight)
    })

    it('should display insights with all key elements', async () => {
      render(<StrategistInsights />)

      await waitFor(() => {
        // Check main title
        expect(screen.getByText('The Strategist AI')).toBeInTheDocument()

        // Check confidence score
        expect(screen.getByText(/87%/i)).toBeInTheDocument()
        expect(screen.getByText(/High Confidence/i)).toBeInTheDocument()

        // Check reasoning section
        expect(screen.getByText('AI Reasoning')).toBeInTheDocument()
        expect(screen.getByText(mockInsight.reasoning)).toBeInTheDocument()

        // Check recommendations count
        expect(screen.getByText(/Priority Recommendations \(2\)/i)).toBeInTheDocument()

        // Check task titles are displayed
        expect(screen.getByText('Complete Math Homework')).toBeInTheDocument()
        expect(screen.getByText('Study for Biology Exam')).toBeInTheDocument()
      })
    })

    it('should display confidence badge with correct variant', async () => {
      render(<StrategistInsights />)

      await waitFor(() => {
        const confidenceBadge = screen.getByText(/87%/i)
        expect(confidenceBadge).toBeInTheDocument()
        // High confidence (>0.8) should have success variant
        expect(confidenceBadge.closest('div')).toHaveClass('bg-green-500')
      })
    })

    it('should toggle reasoning section expand/collapse', async () => {
      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(mockInsight.reasoning)).toBeInTheDocument()
      })

      // Initially expanded - reasoning should be visible
      expect(screen.getByText(mockInsight.reasoning)).toBeVisible()

      // Click to collapse
      const toggleButton = screen.getByRole('button', { name: /AI Reasoning/i })
      fireEvent.click(toggleButton)

      // Reasoning should be hidden
      await waitFor(() => {
        expect(screen.queryByText(mockInsight.reasoning)).not.toBeInTheDocument()
      })

      // Click to expand again
      fireEvent.click(toggleButton)

      // Reasoning should be visible
      await waitFor(() => {
        expect(screen.getByText(mockInsight.reasoning)).toBeInTheDocument()
      })
    })

    it('should display all recommendations', async () => {
      render(<StrategistInsights />)

      await waitFor(() => {
        mockInsight.recommendations.forEach((rec) => {
          expect(screen.getByText(rec.task_title)).toBeInTheDocument()
        })
      })
    })

    it('should show timestamp in human-readable format', async () => {
      render(<StrategistInsights />)

      await waitFor(() => {
        // Should show relative time (e.g., "5 minutes ago", "Just now")
        expect(screen.getByText(/Updated/i)).toBeInTheDocument()
      })
    })
  })

  describe('Refresh Functionality', () => {
    beforeEach(() => {
      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(mockInsight)
    })

    it('should trigger analysis when Refresh button clicked', async () => {
      const updatedInsight: StrategistInsight = {
        ...mockInsight,
        confidence_score: 0.92,
        reasoning: 'Updated reasoning after refresh',
      }

      ;(aiAgentsApi.triggerStrategistAnalysis as jest.Mock).mockResolvedValue(updatedInsight)

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(mockInsight.reasoning)).toBeInTheDocument()
      })

      const refreshButton = screen.getByRole('button', { name: /Refresh/i })
      fireEvent.click(refreshButton)

      // Should show analyzing state
      await waitFor(() => {
        expect(screen.getByText(/Analyzing.../i)).toBeInTheDocument()
      })

      // Verify API was called
      expect(aiAgentsApi.triggerStrategistAnalysis).toHaveBeenCalledWith(true)

      // Wait for updated insights
      await waitFor(() => {
        expect(screen.getByText('Updated reasoning after refresh')).toBeInTheDocument()
        expect(screen.getByText(/92%/i)).toBeInTheDocument()
      })
    })

    it('should disable refresh button while analyzing', async () => {
      ;(aiAgentsApi.triggerStrategistAnalysis as jest.Mock).mockImplementation(
        () => new Promise((resolve) => setTimeout(() => resolve(mockInsight), 100))
      )

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(mockInsight.reasoning)).toBeInTheDocument()
      })

      const refreshButton = screen.getByRole('button', { name: /Refresh/i })
      fireEvent.click(refreshButton)

      // Button should be disabled during analysis
      await waitFor(() => {
        const analyzingButton = screen.getByRole('button', { name: /Analyzing.../i })
        expect(analyzingButton).toBeDisabled()
      })
    })
  })

  describe('Error Handling', () => {
    it('should display error message when fetch fails', async () => {
      const errorMessage = 'Failed to load insights'
      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockRejectedValue(
        new Error(errorMessage)
      )

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(errorMessage)).toBeInTheDocument()
      })
    })

    it('should display error message when analysis fails', async () => {
      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(null)
      ;(aiAgentsApi.triggerStrategistAnalysis as jest.Mock).mockRejectedValue(
        new Error('Analysis failed')
      )

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(/No insights available yet/i)).toBeInTheDocument()
      })

      const analyzeButton = screen.getByRole('button', { name: /Analyze Now/i })
      fireEvent.click(analyzeButton)

      await waitFor(() => {
        expect(screen.getByText('Analysis failed')).toBeInTheDocument()
      })
    })

    it('should allow retry after error', async () => {
      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(null)
      ;(aiAgentsApi.triggerStrategistAnalysis as jest.Mock)
        .mockRejectedValueOnce(new Error('Network error'))
        .mockResolvedValueOnce(mockInsight)

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(/No insights available yet/i)).toBeInTheDocument()
      })

      // First attempt - fails
      const analyzeButton = screen.getByRole('button', { name: /Analyze Now/i })
      fireEvent.click(analyzeButton)

      await waitFor(() => {
        expect(screen.getByText('Network error')).toBeInTheDocument()
      })

      // Second attempt - succeeds
      const retryButton = screen.getByRole('button', { name: /Analyze Now/i })
      fireEvent.click(retryButton)

      await waitFor(() => {
        expect(screen.getByText(mockInsight.reasoning)).toBeInTheDocument()
        expect(screen.queryByText('Network error')).not.toBeInTheDocument()
      })
    })
  })

  describe('Expired Insights', () => {
    it('should show expired badge for expired insights', async () => {
      const expiredInsight: StrategistInsight = {
        ...mockInsight,
        expires_at: '2024-01-01T10:00:00Z', // Past date
      }

      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(expiredInsight)

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText('Expired')).toBeInTheDocument()
      })
    })

    it('should show refresh suggestion for expired insights', async () => {
      const expiredInsight: StrategistInsight = {
        ...mockInsight,
        expires_at: '2024-01-01T10:00:00Z',
      }

      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(expiredInsight)
      ;(aiAgentsApi.needsInsightsRefresh as jest.Mock).mockReturnValue(true)

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(/Insights may be outdated/i)).toBeInTheDocument()
      })
    })
  })

  describe('Confidence Score Variants', () => {
    it('should display medium confidence with yellow badge', async () => {
      const mediumConfidenceInsight: StrategistInsight = {
        ...mockInsight,
        confidence_score: 0.7, // Medium confidence (0.6-0.79)
      }

      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(
        mediumConfidenceInsight
      )

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(/70%/i)).toBeInTheDocument()
        expect(screen.getByText(/Medium Confidence/i)).toBeInTheDocument()
      })
    })

    it('should display low confidence with red badge', async () => {
      const lowConfidenceInsight: StrategistInsight = {
        ...mockInsight,
        confidence_score: 0.5, // Low confidence (<0.6)
      }

      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(lowConfidenceInsight)

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(screen.getByText(/50%/i)).toBeInTheDocument()
        expect(screen.getByText(/Low Confidence/i)).toBeInTheDocument()
      })
    })
  })

  describe('No Recommendations', () => {
    it('should display message when no recommendations available', async () => {
      const noRecsInsight: StrategistInsight = {
        ...mockInsight,
        recommendations: [],
      }

      ;(aiAgentsApi.getStrategistInsights as jest.Mock).mockResolvedValue(noRecsInsight)

      render(<StrategistInsights />)

      await waitFor(() => {
        expect(
          screen.getByText(/All your tasks have optimal priorities/i)
        ).toBeInTheDocument()
      })
    })
  })
})
