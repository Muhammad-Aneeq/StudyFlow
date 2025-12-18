"""
StrategistService - AI Strategist priority calculation algorithm.

Implements The Strategist AI agent that analyzes tasks and generates priority
recommendations based on weighted factors: urgency, importance, difficulty, and workload.

Algorithm ported from Phase 1 console application with adaptations for web platform.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.models.task import Task
from app.models.ai_insight_strategist import AIInsightStrategist
from app.schemas.ai_insight import (
    PriorityFactors,
    PriorityRecommendation,
    StrategistInsightResponse,
)


@dataclass
class PriorityScore:
    """
    Priority score with factor breakdown.

    Represents the calculated priority for a single task with individual
    factor scores that contribute to the total.
    """

    task_id: UUID
    total_score: float  # 0.0 to 1.0
    urgency_score: float  # 0.0 to 1.0
    importance_score: float  # 0.0 to 1.0
    difficulty_score: float  # 0.0 to 1.0
    workload_score: float  # 0.0 to 1.0


def calculate_urgency_score(due_date: Optional[datetime], current_time: datetime) -> float:
    """
    Calculate urgency score based on days until due date (normalized 0.0-1.0).

    This is the PRIMARY factor (40% weight in final score) driving task prioritization.
    Tasks approaching deadlines receive exponentially higher urgency scores.

    Scoring brackets (based on Phase 1 algorithm adapted to 0.0-1.0 scale):
    - Overdue: 1.0 (maximum urgency)
    - Due today (0 days): 0.95 (near maximum urgency)
    - Due tomorrow (1 day): 0.9 (very high urgency)
    - Due in 2-3 days: 0.8 (high urgency)
    - Due in 4-7 days: 0.6 (moderate urgency)
    - Due in 8-14 days: 0.4 (lower urgency)
    - Due in 15+ days: 0.2 (low urgency)
    - No due date: 0.0 (minimum urgency)

    Args:
        due_date: Task due date (UTC datetime)
        current_time: Current datetime for comparison (UTC)

    Returns:
        Urgency score from 0.0 (no urgency) to 1.0 (maximum urgency)
    """
    if due_date is None:
        return 0.0  # No due date = no urgency

    days_until_due = (due_date - current_time).days

    # Overdue
    if days_until_due < 0:
        return 1.0

    # Due today
    if days_until_due == 0:
        return 0.95

    # Due tomorrow
    if days_until_due == 1:
        return 0.9

    # Due within 3 days
    if days_until_due <= 3:
        return 0.8

    # Due within a week
    if days_until_due <= 7:
        return 0.6

    # Due within 2 weeks
    if days_until_due <= 14:
        return 0.4

    # More than 2 weeks away
    return 0.2


def calculate_importance_score(importance: Optional[int]) -> float:
    """
    Calculate importance score based on user-defined importance level (normalized 0.0-1.0).

    This is the SECONDARY factor (30% weight) reflecting user's priority assessment.
    Users rate tasks 1-5 based on how important they consider each assignment.

    Scoring (based on Phase 1 algorithm adapted to 0.0-1.0 scale):
    - Importance 5: 1.0 (maximum importance)
    - Importance 4: 0.8 (high importance)
    - Importance 3: 0.6 (medium importance - default)
    - Importance 2: 0.4 (low importance)
    - Importance 1: 0.2 (minimum importance)
    - No importance set: 0.6 (default to medium)

    Args:
        importance: User-defined importance level (1-5 scale)

    Returns:
        Importance score from 0.0 to 1.0
    """
    if importance is None:
        return 0.6  # Default to medium importance

    # Map 1-5 scale to 0.0-1.0
    importance_map = {
        5: 1.0,
        4: 0.8,
        3: 0.6,
        2: 0.4,
        1: 0.2,
    }

    return importance_map.get(importance, 0.6)


def calculate_difficulty_score(estimated_minutes: Optional[int]) -> float:
    """
    Calculate difficulty score based on estimated time to complete (normalized 0.0-1.0).

    This is a TERTIARY factor (20% weight) representing task complexity.
    Longer tasks are prioritized higher to avoid procrastination on big assignments.

    Scoring brackets (based on estimated time):
    - 4+ hours (240+ minutes): 1.0 (very difficult/time-consuming)
    - 2-4 hours (121-240 minutes): 0.8 (difficult)
    - 1-2 hours (61-120 minutes): 0.6 (moderate)
    - 30-60 minutes: 0.4 (easy)
    - Under 30 minutes: 0.2 (very easy)
    - No estimate: 0.5 (default to moderate)

    Args:
        estimated_minutes: Estimated time to complete task in minutes

    Returns:
        Difficulty score from 0.0 to 1.0
    """
    if estimated_minutes is None:
        return 0.5  # Default to moderate difficulty

    if estimated_minutes > 240:  # Over 4 hours
        return 1.0
    elif estimated_minutes > 120:  # 2-4 hours
        return 0.8
    elif estimated_minutes > 60:  # 1-2 hours
        return 0.6
    elif estimated_minutes > 30:  # 30-60 minutes
        return 0.4
    else:  # Under 30 minutes
        return 0.2


def calculate_workload_score(task: Task, all_tasks: list[Task]) -> float:
    """
    Calculate workload distribution score for course balance (normalized 0.0-1.0).

    This is a MINOR factor (10% weight) promoting balanced work across courses.
    Tasks in heavily loaded courses get higher priority to prevent bottlenecks.

    Scoring:
    - Task in most loaded course: 1.0
    - Task in least loaded course: count/max_count (proportional)
    - Task without course: 0.5 (default/neutral)

    Algorithm:
    1. Count incomplete tasks per course
    2. Find course with maximum task count
    3. Score = course_task_count / max_task_count

    Args:
        task: Target task to score
        all_tasks: All user's tasks for workload comparison

    Returns:
        Workload score from 0.0 to 1.0
    """
    if task.course_id is None:
        return 0.5  # No course = neutral score

    # Count incomplete tasks per course
    course_counts: dict[UUID, int] = defaultdict(int)
    for t in all_tasks:
        if t.course_id and not t.completed:
            course_counts[t.course_id] += 1

    if not course_counts:
        return 0.5  # No tasks in any course

    max_count = max(course_counts.values())
    task_course_count = course_counts.get(task.course_id, 0)

    if max_count == 0:
        return 0.5

    # Normalize to 0.0-1.0
    return task_course_count / max_count


class StrategistService:
    """
    Service for AI Strategist priority calculation and insight generation.

    Implements The Strategist AI agent that analyzes tasks and provides
    priority recommendations based on weighted factor analysis.

    Priority Formula:
    total_score = (urgency * 0.4) + (importance * 0.3) + (difficulty * 0.2) + (workload * 0.1)

    Each factor is normalized to 0.0-1.0, resulting in total_score ranging from 0.0 to 1.0.
    """

    # Factor weights (must sum to 1.0)
    URGENCY_WEIGHT = 0.4  # 40% - primary driver
    IMPORTANCE_WEIGHT = 0.3  # 30% - user priority
    DIFFICULTY_WEIGHT = 0.2  # 20% - task complexity
    WORKLOAD_WEIGHT = 0.1  # 10% - course balance

    # Priority thresholds for categorization
    URGENT_THRESHOLD = 0.85  # >= 0.85 = URGENT
    HIGH_THRESHOLD = 0.65  # >= 0.65 = HIGH
    MEDIUM_THRESHOLD = 0.40  # >= 0.40 = MEDIUM
    # < 0.40 = LOW

    def calculate_priority_scores(self, tasks: list[Task]) -> dict[UUID, PriorityScore]:
        """
        Calculate priority scores for all tasks.

        Applies weighted algorithm to each task, computing individual factor scores
        and combining them into total priority score.

        Args:
            tasks: List of user's tasks to analyze

        Returns:
            Dictionary mapping task_id to PriorityScore with factor breakdown
        """
        current_time = datetime.now(timezone.utc)
        scores: dict[UUID, PriorityScore] = {}

        for task in tasks:
            # Calculate individual factor scores (all normalized 0.0-1.0)
            urgency = calculate_urgency_score(task.due_date, current_time)
            importance = calculate_importance_score(task.importance)
            difficulty = calculate_difficulty_score(task.estimated_minutes)
            workload = calculate_workload_score(task, tasks)

            # Apply weights to calculate total score
            total = (
                urgency * self.URGENCY_WEIGHT +
                importance * self.IMPORTANCE_WEIGHT +
                difficulty * self.DIFFICULTY_WEIGHT +
                workload * self.WORKLOAD_WEIGHT
            )

            scores[task.id] = PriorityScore(
                task_id=task.id,
                total_score=total,
                urgency_score=urgency,
                importance_score=importance,
                difficulty_score=difficulty,
                workload_score=workload,
            )

        return scores

    def categorize_priority(self, score: float) -> str:
        """
        Categorize priority score into LOW/MEDIUM/HIGH.

        Maps continuous score (0.0-1.0) to discrete priority levels for display.

        Args:
            score: Priority score (0.0-1.0)

        Returns:
            Priority category: "LOW", "MEDIUM", or "HIGH"
        """
        if score >= self.URGENT_THRESHOLD:
            return "HIGH"  # Treat URGENT as HIGH for task priority enum
        elif score >= self.HIGH_THRESHOLD:
            return "HIGH"
        elif score >= self.MEDIUM_THRESHOLD:
            return "MEDIUM"
        else:
            return "LOW"

    def generate_reasoning(self, tasks: list[Task], recommendations: list[PriorityRecommendation]) -> str:
        """
        Generate human-readable reasoning explaining priority recommendations.

        Creates natural language explanation focusing on top 3-5 recommended tasks.
        Explains primary factors driving each recommendation with actionable advice.

        Args:
            tasks: All user's tasks
            recommendations: Ordered priority recommendations (highest score first)

        Returns:
            Multi-sentence reasoning text explaining prioritization
        """
        if not recommendations:
            return "No tasks to prioritize. Add tasks to get AI recommendations."

        # Focus on top 3 recommendations
        top_recs = recommendations[:3]
        reasoning_parts = []

        for rec in top_recs:
            # Find the task
            task = next((t for t in tasks if t.id == rec.task_id), None)
            if not task:
                continue

            # Determine primary factor (weighted contribution to total score)
            factors = rec.factors
            weighted_urgency = factors.urgency * self.URGENCY_WEIGHT
            weighted_importance = factors.importance * self.IMPORTANCE_WEIGHT
            weighted_difficulty = factors.difficulty * self.DIFFICULTY_WEIGHT

            primary_factor = "urgency"
            primary_value = weighted_urgency

            if weighted_importance > primary_value:
                primary_factor = "importance"
                primary_value = weighted_importance

            if weighted_difficulty > primary_value:
                primary_factor = "difficulty"
                primary_value = weighted_difficulty

            # Generate explanation based on primary factor
            if primary_factor == "urgency" and task.due_date:
                days_until = (task.due_date - datetime.now(timezone.utc)).days
                if days_until <= 0:
                    time_desc = "overdue"
                elif days_until == 1:
                    time_desc = "due tomorrow"
                elif days_until <= 3:
                    time_desc = f"due in {days_until} days"
                else:
                    time_desc = f"due in {days_until} days"

                reasoning_parts.append(
                    f"'{task.title}' should be prioritized due to its {time_desc} deadline."
                )

            elif primary_factor == "importance":
                reasoning_parts.append(
                    f"'{task.title}' is flagged as high importance and requires your attention."
                )

            elif primary_factor == "difficulty":
                if task.estimated_minutes:
                    hours = task.estimated_minutes / 60
                    reasoning_parts.append(
                        f"'{task.title}' is a substantial task (estimated {hours:.1f} hours) that shouldn't be postponed."
                    )
                else:
                    reasoning_parts.append(
                        f"'{task.title}' is a complex task that requires dedicated time."
                    )

        # Add workload advice if applicable
        if len(recommendations) > 3:
            reasoning_parts.append(
                f"You have {len(recommendations)} tasks requiring attention. Focus on completing the top priorities first to build momentum."
            )

        return " ".join(reasoning_parts)

    async def analyze_tasks(
        self,
        user_id: UUID,
        tasks: list[Task],
        db: Optional[AsyncSession] = None
    ) -> StrategistInsightResponse:
        """
        Analyze tasks and generate priority recommendations.

        Main entry point for Strategist analysis. Calculates priority scores,
        generates recommendations, creates reasoning, and optionally persists insight.

        Args:
            user_id: UUID of user owning these tasks
            tasks: List of user's tasks to analyze
            db: Optional database session for persisting insight

        Returns:
            StrategistInsightResponse with recommendations and reasoning
        """
        # Filter to incomplete tasks only
        incomplete_tasks = [t for t in tasks if not t.completed]

        if not incomplete_tasks:
            # No tasks to analyze
            return StrategistInsightResponse(
                id=UUID("00000000-0000-0000-0000-000000000000"),
                recommendations=[],
                reasoning="No incomplete tasks found. Great job staying on top of your work!",
                confidence_score=1.0,
                created_at=datetime.now(timezone.utc),
                expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            )

        # Calculate priority scores for all incomplete tasks
        scores = self.calculate_priority_scores(incomplete_tasks)

        # Create recommendations sorted by score (highest first)
        recommendations = []
        for task in incomplete_tasks:
            score_data = scores[task.id]
            recommendations.append(
                PriorityRecommendation(
                    task_id=task.id,
                    task_title=task.title,
                    current_priority=task.priority.value,
                    recommended_priority=self.categorize_priority(score_data.total_score),
                    score=score_data.total_score,
                    factors=PriorityFactors(
                        urgency=score_data.urgency_score,
                        importance=score_data.importance_score,
                        difficulty=score_data.difficulty_score,
                        workload=score_data.workload_score,
                    ),
                )
            )

        # Sort by score descending
        recommendations.sort(key=lambda r: r.score, reverse=True)

        # Generate reasoning
        reasoning = self.generate_reasoning(incomplete_tasks, recommendations)

        # Create insight response
        created_at = datetime.now(timezone.utc)
        expires_at = created_at + timedelta(hours=24)

        # If database session provided, persist insight
        if db:
            insight = await self.create_insight(
                db=db,
                user_id=user_id,
                recommendations=recommendations,
                reasoning=reasoning,
            )
            return StrategistInsightResponse(
                id=insight.id,
                recommendations=recommendations,
                reasoning=reasoning,
                confidence_score=1.0,
                created_at=insight.created_at,
                expires_at=insight.expires_at,
            )
        else:
            # Return response without persisting
            return StrategistInsightResponse(
                id=UUID("00000000-0000-0000-0000-000000000000"),
                recommendations=recommendations,
                reasoning=reasoning,
                confidence_score=1.0,
                created_at=created_at,
                expires_at=expires_at,
            )

    async def create_insight(
        self,
        db: AsyncSession,
        user_id: UUID,
        recommendations: list[PriorityRecommendation],
        reasoning: str,
    ) -> AIInsightStrategist:
        """
        Persist AI insight to database.

        Creates AIInsightStrategist record with 24-hour expiration.

        Args:
            db: Database session
            user_id: User UUID
            recommendations: Priority recommendations
            reasoning: Explanation text

        Returns:
            Created AIInsightStrategist model instance
        """
        # Convert recommendations to JSON-serializable dict
        recommendations_dict = {
            "recommendations": [rec.model_dump() for rec in recommendations]
        }

        # Extract affected task IDs
        affected_task_ids = [rec.task_id for rec in recommendations]

        # Create insight
        insight = AIInsightStrategist(
            user_id=user_id,
            recommended_priority=recommendations_dict,
            reasoning=reasoning,
            affected_task_ids=affected_task_ids,
        )


        # Log strategist analysis to activity stream (T199)
        try:
            from app.models.activity_stream_entry import EventType
            from app.repositories.activity_stream_repository import ActivityStreamRepository
            
            activity_repo = ActivityStreamRepository(db)
            await activity_repo.create_entry(
                user_id=user_id,
                event_type=EventType.STRATEGIST_ANALYSIS,
                description=f"Strategist analyzed {len(affected_task_ids)} tasks and generated {len(recommendations)} priority recommendations",
                task_id=None,
                metadata={
                    "insight_count": len(recommendations),
                    "tasks_analyzed": len(affected_task_ids),
                    "confidence_score": 1.0,
                },
            )
        except Exception as e:
            # Activity logging should never break AI operations
            pass

        return insight

    async def get_latest_valid_insight(
        self,
        db: AsyncSession,
        user_id: UUID
    ) -> Optional[AIInsightStrategist]:
        """
        Get latest non-expired insight for user.

        Queries for most recent insight that hasn't expired yet.

        Args:
            db: Database session
            user_id: User UUID

        Returns:
            Latest valid AIInsightStrategist or None if no valid insights found
        """
        current_time = datetime.now(timezone.utc)

        query = select(AIInsightStrategist).where(
            and_(
                AIInsightStrategist.user_id == user_id,
                AIInsightStrategist.expires_at > current_time
            )
        ).order_by(AIInsightStrategist.created_at.desc()).limit(1)

        result = await db.execute(query)
        return result.scalar_one_or_none()
