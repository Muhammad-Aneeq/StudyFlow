// File: frontend/components/ai/ScheduleBlock.tsx
// Description: Individual schedule block component for displaying study sessions and breaks

'use client'

import * as React from 'react'
import { BookOpen, Coffee, Clock } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import {
  formatScheduleTime,
  formatDuration,
  type ScheduleBlock as ScheduleBlockType,
} from '@/types/ai-insight'
import { cn } from '@/lib/utils'

interface ScheduleBlockProps {
  block: ScheduleBlockType
  onClick?: () => void
  className?: string
}

/**
 * Get color scheme based on block type
 */
function getBlockColors(blockType: 'study' | 'break'): {
  border: string
  background: string
  iconColor: string
  badgeVariant: 'default' | 'secondary'
} {
  if (blockType === 'break') {
    return {
      border: 'border-gray-300',
      background: 'bg-gray-50 hover:bg-gray-100',
      iconColor: 'text-gray-600',
      badgeVariant: 'secondary',
    }
  }

  return {
    border: 'border-blue-300',
    background: 'bg-blue-50 hover:bg-blue-100',
    iconColor: 'text-blue-600',
    badgeVariant: 'default',
  }
}

/**
 * Individual schedule block component
 * Displays a single time block (study session or break) with time, duration, and visual styling
 */
export function ScheduleBlock({ block, onClick, className }: ScheduleBlockProps) {
  const colors = getBlockColors(block.block_type)
  const isClickable = onClick && block.block_type === 'study'

  const startTime = formatScheduleTime(block.start_time)
  const endTime = formatScheduleTime(block.end_time)
  const duration = formatDuration(block.duration_minutes)

  return (
    <div
      onClick={isClickable ? onClick : undefined}
      className={cn(
        'relative flex items-center gap-3 p-3 rounded-lg border-l-4 transition-colors',
        colors.border,
        colors.background,
        isClickable && 'cursor-pointer',
        className
      )}
      title={block.reasoning || undefined}
    >
      {/* Icon */}
      <div className="flex-shrink-0">
        {block.block_type === 'study' ? (
          <BookOpen className={cn('h-5 w-5', colors.iconColor)} />
        ) : (
          <Coffee className={cn('h-5 w-5', colors.iconColor)} />
        )}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        {/* Title */}
        <div className="flex items-center gap-2 mb-1">
          <h5
            className={cn(
              'font-medium text-sm truncate',
              block.block_type === 'study' ? 'text-foreground' : 'text-muted-foreground'
            )}
          >
            {block.task_title}
          </h5>
          {block.block_type === 'break' && (
            <Badge variant={colors.badgeVariant} className="text-xs">
              Break
            </Badge>
          )}
        </div>

        {/* Time and duration */}
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <Clock className="h-3 w-3" />
          <span>
            {startTime} - {endTime}
          </span>
          <span className="text-muted-foreground/60">•</span>
          <span className="font-medium">{duration}</span>
        </div>
      </div>

      {/* Reasoning tooltip indicator */}
      {block.reasoning && (
        <div className="flex-shrink-0">
          <div
            className="h-2 w-2 rounded-full bg-blue-400"
            title="Hover for AI reasoning"
          />
        </div>
      )}
    </div>
  )
}
