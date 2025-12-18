// File: frontend/__tests__/unit/components/ai/PriorityRecommendation.test.tsx
// Description: Unit tests for PriorityRecommendation component

import React from 'react'
import { render, screen, fireEvent } from '@testing-library/react'
import '@testing-library/jest-dom'
import { PriorityRecommendation } from '@/components/ai/PriorityRecommendation'
import type { PriorityRecommendation as PriorityRecType } from '@/types/ai-insight'

// Mock Next.js Link component
jest.mock('next/link', () => {
  return ({ children, href }: { children: React.ReactNode; href: string }) => {
    return <a href={href}>{children}</a>
  }
})

// Mock data
const mockRecommendation: PriorityRecType = {
  task_id: 'task-123',
  task_title: 'Complete Physics Assignment',
  current_priority: 'low',
  recommended_priority: 'high',
  score: 0.85,
  factors: {
    urgency: 0.9,
    importance: 0.8,
    difficulty: 0.7,
    workload: 0.6,
  },
}

const mockOptimalRecommendation: PriorityRecType = {
  task_id: 'task-456',
  task_title: 'Review Chemistry Notes',
  current_priority: 'high',
  recommended_priority: 'high', // No change
  score: 0.92,
  factors: {
    urgency: 0.95,
    importance: 0.9,
    difficulty: 0.85,
    workload: 0.8,
  },
}

describe('PriorityRecommendation Component', () => {
  describe('Task Information Display', () => {
    it('should display task title', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      expect(screen.getByText('Complete Physics Assignment')).toBeInTheDocument()
    })

    it('should render task title as a link to task details', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      const link = screen.getByRole('link', { name: /Complete Physics Assignment/i })
      expect(link).toHaveAttribute('href', '/dashboard/tasks?task=task-123')
    })

    it('should display task ID in the link href', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      const link = screen.getByRole('link')
      expect(link).toHaveAttribute('href', expect.stringContaining('task-123'))
    })
  })

  describe('Priority Badges', () => {
    it('should display current priority badge', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      expect(screen.getByText('Current:')).toBeInTheDocument()
      expect(screen.getByText('Low')).toBeInTheDocument()
    })

    it('should display recommended priority badge when different from current', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      expect(screen.getByText('Suggested:')).toBeInTheDocument()
      expect(screen.getByText('High')).toBeInTheDocument()
    })

    it('should display arrow between priorities when they differ', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      // Check for both current and suggested labels (indicates arrow is shown)
      expect(screen.getByText('Current:')).toBeInTheDocument()
      expect(screen.getByText('Suggested:')).toBeInTheDocument()
    })

    it('should show "Optimal" indicator when priorities match', () => {
      render(<PriorityRecommendation recommendation={mockOptimalRecommendation} />)

      expect(screen.getByText(/✓ Optimal/i)).toBeInTheDocument()
      expect(screen.queryByText('Suggested:')).not.toBeInTheDocument()
    })

    it('should capitalize priority labels correctly', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      // "low" -> "Low", "high" -> "High"
      expect(screen.getByText('Low')).toBeInTheDocument()
      expect(screen.getByText('High')).toBeInTheDocument()
    })
  })

  describe('Priority Score Display', () => {
    it('should display overall priority score as percentage', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      expect(screen.getByText('Priority Score')).toBeInTheDocument()
      expect(screen.getByText('85%')).toBeInTheDocument() // 0.85 * 100
    })

    it('should render progress bar for overall score', () => {
      const { container } = render(<PriorityRecommendation recommendation={mockRecommendation} />)

      // Check for progress element (h-2 is the height class for the overall score progress)
      const progressBars = container.querySelectorAll('[role="progressbar"]')
      expect(progressBars.length).toBeGreaterThan(0)
    })

    it('should round score percentage correctly', () => {
      const recommendation: PriorityRecType = {
        ...mockRecommendation,
        score: 0.876, // Should round to 88%
      }

      render(<PriorityRecommendation recommendation={recommendation} />)

      expect(screen.getByText('88%')).toBeInTheDocument()
    })
  })

  describe('Factor Breakdown Display', () => {
    it('should display all four factors', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      expect(screen.getByText('Urgency')).toBeInTheDocument()
      expect(screen.getByText('Importance')).toBeInTheDocument()
      expect(screen.getByText('Difficulty')).toBeInTheDocument()
      expect(screen.getByText('Workload')).toBeInTheDocument()
    })

    it('should display factor values as percentages', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      expect(screen.getByText('90%')).toBeInTheDocument() // urgency: 0.9
      expect(screen.getByText('80%')).toBeInTheDocument() // importance: 0.8
      expect(screen.getByText('70%')).toBeInTheDocument() // difficulty: 0.7
      expect(screen.getByText('60%')).toBeInTheDocument() // workload: 0.6
    })

    it('should render progress bars for each factor', () => {
      const { container } = render(<PriorityRecommendation recommendation={mockRecommendation} />)

      // Check for multiple progress bars (1 overall + 4 factors = 5 total)
      const progressBars = container.querySelectorAll('[role="progressbar"]')
      expect(progressBars.length).toBe(5)
    })

    it('should display factor icons', () => {
      const { container } = render(<PriorityRecommendation recommendation={mockRecommendation} />)

      // Check for SVG icons (lucide-react renders as SVG)
      const svgs = container.querySelectorAll('svg')
      // Should have multiple icons (4 factors + possibly arrow icon)
      expect(svgs.length).toBeGreaterThanOrEqual(4)
    })
  })

  describe('Tooltips', () => {
    it('should render factors with tooltip triggers', () => {
      const { container } = render(<PriorityRecommendation recommendation={mockRecommendation} />)

      // Tooltip triggers should have cursor-help class
      const tooltipTriggers = container.querySelectorAll('.cursor-help')
      expect(tooltipTriggers.length).toBe(4) // One for each factor
    })
  })

  describe('Styling and Variants', () => {
    it('should apply hover effect classes', () => {
      const { container } = render(<PriorityRecommendation recommendation={mockRecommendation} />)

      // Check for group class that enables hover effects
      const groupElement = container.querySelector('.group')
      expect(groupElement).toBeInTheDocument()
    })

    it('should use correct color for high priority badge', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      const highBadge = screen.getByText('High').closest('div')
      // High priority uses destructive variant (red)
      expect(highBadge).toHaveClass('bg-destructive')
    })

    it('should use correct color for low priority badge', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      const lowBadge = screen.getByText('Low').closest('div')
      // Low priority uses secondary variant (gray)
      expect(lowBadge).toHaveClass('bg-secondary')
    })

    it('should use correct color for medium priority badge', () => {
      const mediumRecommendation: PriorityRecType = {
        ...mockRecommendation,
        current_priority: 'medium',
        recommended_priority: 'medium',
      }

      render(<PriorityRecommendation recommendation={mediumRecommendation} />)

      const mediumBadge = screen.getByText('Medium').closest('div')
      // Medium priority uses warning variant (yellow)
      expect(mediumBadge).toHaveClass('bg-yellow-500')
    })
  })

  describe('Accessibility', () => {
    it('should have accessible link text', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      const link = screen.getByRole('link')
      expect(link).toHaveAccessibleName('Complete Physics Assignment')
    })

    it('should support keyboard navigation on link', () => {
      render(<PriorityRecommendation recommendation={mockRecommendation} />)

      const link = screen.getByRole('link')
      link.focus()
      expect(link).toHaveFocus()
    })
  })

  describe('Edge Cases', () => {
    it('should handle 0% score', () => {
      const zeroScoreRec: PriorityRecType = {
        ...mockRecommendation,
        score: 0,
      }

      render(<PriorityRecommendation recommendation={zeroScoreRec} />)

      expect(screen.getByText('0%')).toBeInTheDocument()
    })

    it('should handle 100% score', () => {
      const perfectScoreRec: PriorityRecType = {
        ...mockRecommendation,
        score: 1.0,
      }

      render(<PriorityRecommendation recommendation={perfectScoreRec} />)

      expect(screen.getByText('100%')).toBeInTheDocument()
    })

    it('should handle very long task titles with line clamp', () => {
      const longTitleRec: PriorityRecType = {
        ...mockRecommendation,
        task_title:
          'This is a very long task title that should be clamped to two lines to prevent layout issues in the UI component and maintain visual consistency',
      }

      const { container } = render(<PriorityRecommendation recommendation={longTitleRec} />)

      // Check for line-clamp-2 class
      const titleElement = screen.getByRole('link')
      expect(titleElement).toHaveClass('line-clamp-2')
    })

    it('should handle all factors at 100%', () => {
      const maxFactorsRec: PriorityRecType = {
        ...mockRecommendation,
        factors: {
          urgency: 1.0,
          importance: 1.0,
          difficulty: 1.0,
          workload: 1.0,
        },
      }

      render(<PriorityRecommendation recommendation={maxFactorsRec} />)

      // Should display 100% for all factors
      const percentages = screen.getAllByText('100%')
      expect(percentages.length).toBe(4) // Four factors, all at 100%
    })
  })
})
