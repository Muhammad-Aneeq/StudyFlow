// File: frontend/components/ai/StrategistInsights.tsx
// Description: Main AI Strategist insights component with recommendations display

'use client'

import * as React from 'react'
import { useState, useEffect } from 'react'
import { Brain, RefreshCw, ChevronDown, ChevronUp, AlertCircle, Sparkles } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { PriorityRecommendation } from './PriorityRecommendation'
import {
  getStrategistInsights,
  triggerStrategistAnalysis,
  needsInsightsRefresh,
  formatInsightTimestamp,
} from '@/lib/api/ai-agents'
import {
  getConfidenceLevel,
  formatConfidenceScore,
  areInsightsExpired,
  type StrategistInsight,
} from '@/types/ai-insight'

/**
 * Get badge variant based on confidence level
 */
function getConfidenceBadgeVariant(score: number): 'success' | 'warning' | 'destructive' {
  const level = getConfidenceLevel(score)
  switch (level) {
    case 'high':
      return 'success'
    case 'medium':
      return 'warning'
    case 'low':
      return 'destructive'
  }
}

/**
 * Get confidence level label
 */
function getConfidenceLevelLabel(score: number): string {
  const level = getConfidenceLevel(score)
  switch (level) {
    case 'high':
      return 'High Confidence'
    case 'medium':
      return 'Medium Confidence'
    case 'low':
      return 'Low Confidence'
  }
}

/**
 * Main AI Strategist insights component
 * Displays priority recommendations, reasoning, and confidence score
 */
export function StrategistInsights() {
  const [insights, setInsights] = useState<StrategistInsight | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [isExpanded, setIsExpanded] = useState(true)

  // Fetch insights on mount
  useEffect(() => {
    loadInsights()
  }, [])

  /**
   * Load existing insights from API
   */
  const loadInsights = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const data = await getStrategistInsights()
      setInsights(data)
    } catch (err: any) {
      // Check if it's an authentication error (401)
      if (err?.response?.status === 401) {
        setError('Please log in to view AI insights')
      } else {
        setError(err instanceof Error ? err.message : 'Failed to load insights')
      }
    } finally {
      setIsLoading(false)
    }
  }

  /**
   * Trigger new analysis
   */
  const handleAnalyze = async () => {
    setIsAnalyzing(true)
    setError(null)
    try {
      // Force refresh to get new analysis
      const data = await triggerStrategistAnalysis(true)
      setInsights(data)
      setIsExpanded(true) // Auto-expand when new insights arrive
    } catch (err: any) {
      // Check if it's an authentication error (401)
      if (err?.response?.status === 401) {
        setError('Please log in to analyze tasks')
      } else {
        setError(err instanceof Error ? err.message : 'Failed to analyze tasks')
      }
    } finally {
      setIsAnalyzing(false)
    }
  }

  // Loading state
  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Brain className="h-5 w-5 text-purple-600" />
            <CardTitle className="text-lg">AI Strategist</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col items-center justify-center py-8">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
            <p className="mt-4 text-sm text-muted-foreground">Loading insights...</p>
          </div>
        </CardContent>
      </Card>
    )
  }

  // Empty state - no insights yet
  if (!insights) {
    return (
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Brain className="h-5 w-5 text-purple-600" />
            <CardTitle className="text-lg">AI Strategist</CardTitle>
          </div>
          <CardDescription>Get intelligent priority recommendations</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-6">
            <Sparkles className="h-12 w-12 mx-auto text-muted-foreground/50 mb-3" />
            <p className="text-sm text-muted-foreground mb-4">
              No insights available yet. Add some tasks and let the AI analyze your priorities.
            </p>
            <Button onClick={handleAnalyze} disabled={isAnalyzing} size="sm">
              {isAnalyzing ? (
                <>
                  <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <Brain className="mr-2 h-4 w-4" />
                  Analyze Now
                </>
              )}
            </Button>
          </div>
        </CardContent>
      </Card>
    )
  }

  const isExpired = areInsightsExpired(insights.expires_at)
  const needsRefresh = needsInsightsRefresh(insights)
  const hasRecommendations = insights.recommendations.length > 0

  return (
    <Card className="relative overflow-hidden">
      {/* Gradient header decoration */}
      <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-purple-500 via-pink-500 to-orange-500" />

      <CardHeader>
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-2 flex-1 min-w-0">
            <Brain className="h-5 w-5 text-purple-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1 min-w-0">
              <CardTitle className="text-lg">The Strategist AI</CardTitle>
              <CardDescription className="mt-1">
                Intelligent task prioritization powered by AI
              </CardDescription>
            </div>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={handleAnalyze}
            disabled={isAnalyzing}
            className="flex-shrink-0"
          >
            {isAnalyzing ? (
              <>
                <RefreshCw className="mr-2 h-3 w-3 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <RefreshCw className="mr-2 h-3 w-3" />
                Refresh
              </>
            )}
          </Button>
        </div>

        {/* Metadata row */}
        <div className="flex flex-wrap items-center gap-2 pt-3">
          {/* Confidence badge */}
          <Badge variant={getConfidenceBadgeVariant(insights.confidence_score)}>
            {formatConfidenceScore(insights.confidence_score)} {getConfidenceLevelLabel(insights.confidence_score)}
          </Badge>

          {/* Timestamp */}
          <span className="text-xs text-muted-foreground">
            Updated {formatInsightTimestamp(insights.created_at)}
          </span>

          {/* Expired indicator */}
          {isExpired && (
            <Badge variant="destructive" className="text-xs">
              Expired
            </Badge>
          )}
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Error message */}
        {error && (
          <div className="rounded-md bg-destructive/10 p-3 text-sm text-destructive flex items-start gap-2">
            <AlertCircle className="h-4 w-4 flex-shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        {/* Reasoning section */}
        <div>
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="flex items-center justify-between w-full text-left group"
          >
            <h4 className="text-sm font-semibold text-foreground group-hover:text-primary transition-colors">
              AI Reasoning
            </h4>
            {isExpanded ? (
              <ChevronUp className="h-4 w-4 text-muted-foreground" />
            ) : (
              <ChevronDown className="h-4 w-4 text-muted-foreground" />
            )}
          </button>

          {isExpanded && (
            <div className="mt-2 p-3 rounded-lg bg-muted/50 text-sm text-foreground leading-relaxed">
              {insights.reasoning}
            </div>
          )}
        </div>

        {/* Recommendations section */}
        {hasRecommendations && (
          <div>
            <h4 className="text-sm font-semibold text-foreground mb-3">
              Priority Recommendations ({insights.recommendations.length})
            </h4>
            <div className="grid gap-3 sm:grid-cols-1 lg:grid-cols-1">
              {insights.recommendations.map((rec) => (
                <PriorityRecommendation key={rec.task_id} recommendation={rec} />
              ))}
            </div>
          </div>
        )}

        {/* No recommendations message */}
        {!hasRecommendations && (
          <div className="text-center py-4">
            <p className="text-sm text-muted-foreground">
              All your tasks have optimal priorities! Keep up the great work.
            </p>
          </div>
        )}

        {/* Refresh suggestion */}
        {needsRefresh && !isAnalyzing && (
          <div className="rounded-md bg-blue-50 dark:bg-blue-950/20 p-3 text-sm text-blue-900 dark:text-blue-100">
            <div className="flex items-start gap-2">
              <AlertCircle className="h-4 w-4 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium">Insights may be outdated</p>
                <p className="text-blue-700 dark:text-blue-300 mt-1">
                  Click "Refresh" to get the latest recommendations based on your current tasks.
                </p>
              </div>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
