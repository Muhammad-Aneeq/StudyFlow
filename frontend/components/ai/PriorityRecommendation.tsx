// File: frontend/components/ai/PriorityRecommendation.tsx
// Description: Display a single priority recommendation from the AI Strategist

'use client'

import * as React from 'react'
import Link from 'next/link'
import { ArrowRight, TrendingUp, Clock, AlertCircle, BarChart3 } from 'lucide-react'

import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip'
import type { PriorityRecommendation, PriorityFactors } from '@/types/ai-insight'
import type { TaskPriority } from '@/types/task'

interface PriorityRecommendationProps {
  recommendation: PriorityRecommendation
}

/**
 * Get badge variant based on priority level
 */
function getPriorityVariant(priority: TaskPriority): 'destructive' | 'warning' | 'secondary' {
  switch (priority) {
    case 'high':
      return 'destructive'
    case 'medium':
      return 'warning'
    case 'low':
      return 'secondary'
  }
}

/**
 * Get priority label with capitalization
 */
function getPriorityLabel(priority: TaskPriority): string {
  return priority.charAt(0).toUpperCase() + priority.slice(1)
}

/**
 * Factor configuration for display
 */
interface FactorConfig {
  key: keyof PriorityFactors
  label: string
  icon: React.ElementType
  color: string
  description: string
}

const FACTOR_CONFIGS: FactorConfig[] = [
  {
    key: 'urgency',
    label: 'Urgency',
    icon: Clock,
    color: 'text-red-600',
    description: 'How soon the task is due',
  },
  {
    key: 'importance',
    label: 'Importance',
    icon: AlertCircle,
    color: 'text-blue-600',
    description: 'User-defined importance rating',
  },
  {
    key: 'difficulty',
    label: 'Difficulty',
    icon: TrendingUp,
    color: 'text-orange-600',
    description: 'Estimated time and complexity',
  },
  {
    key: 'workload',
    label: 'Workload',
    icon: BarChart3,
    color: 'text-purple-600',
    description: 'Course workload balance',
  },
]

/**
 * Display a single priority recommendation card
 * Shows task info, current vs recommended priority, and factor breakdown
 */
export function PriorityRecommendation({ recommendation }: PriorityRecommendationProps) {
  const {
    task_id,
    task_title,
    current_priority,
    recommended_priority,
    score,
    factors,
  } = recommendation

  const hasChange = current_priority !== recommended_priority

  return (
    <div className="group relative rounded-lg border bg-card p-4 transition-all hover:shadow-md">
      {/* Task title and link */}
      <div className="mb-3">
        <Link
          href={`/dashboard/tasks?task=${task_id}`}
          className="text-sm font-medium text-foreground hover:text-primary transition-colors line-clamp-2"
        >
          {task_title}
        </Link>
      </div>

      {/* Priority badges */}
      <div className="mb-3 flex items-center gap-2 flex-wrap">
        <div className="flex items-center gap-1.5">
          <span className="text-xs text-muted-foreground">Current:</span>
          <Badge variant={getPriorityVariant(current_priority)} className="text-xs">
            {getPriorityLabel(current_priority)}
          </Badge>
        </div>

        {hasChange && (
          <>
            <ArrowRight className="h-3 w-3 text-muted-foreground" />
            <div className="flex items-center gap-1.5">
              <span className="text-xs text-muted-foreground">Suggested:</span>
              <Badge variant={getPriorityVariant(recommended_priority)} className="text-xs">
                {getPriorityLabel(recommended_priority)}
              </Badge>
            </div>
          </>
        )}

        {!hasChange && (
          <div className="flex items-center gap-1.5">
            <span className="text-xs text-green-600 font-medium">✓ Optimal</span>
          </div>
        )}
      </div>

      {/* Overall score */}
      <div className="mb-3">
        <div className="flex items-center justify-between mb-1">
          <span className="text-xs font-medium text-muted-foreground">Priority Score</span>
          <span className="text-xs font-semibold text-foreground">
            {Math.round(score * 100)}%
          </span>
        </div>
        <Progress value={score * 100} className="h-2" />
      </div>

      {/* Factor breakdown */}
      <div className="space-y-2">
        <div className="text-xs font-medium text-muted-foreground mb-1.5">Factors</div>
        <div className="grid grid-cols-2 gap-2">
          {FACTOR_CONFIGS.map((config) => {
            const Icon = config.icon
            const value = factors[config.key]
            const percentage = Math.round(value * 100)

            return (
              <TooltipProvider key={config.key}>
                <Tooltip>
                  <TooltipTrigger asChild>
                    <div className="flex items-center gap-1.5 cursor-help">
                      <Icon className={`h-3 w-3 ${config.color} flex-shrink-0`} />
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between gap-1 mb-0.5">
                          <span className="text-xs text-muted-foreground truncate">
                            {config.label}
                          </span>
                          <span className="text-xs font-medium text-foreground">
                            {percentage}%
                          </span>
                        </div>
                        <Progress value={value * 100} className="h-1" />
                      </div>
                    </div>
                  </TooltipTrigger>
                  <TooltipContent side="top" className="max-w-[200px]">
                    <p className="text-xs">{config.description}</p>
                  </TooltipContent>
                </Tooltip>
              </TooltipProvider>
            )
          })}
        </div>
      </div>

      {/* Hover indicator */}
      <div className="absolute inset-0 rounded-lg ring-2 ring-primary/0 group-hover:ring-primary/20 transition-all pointer-events-none" />
    </div>
  )
}
