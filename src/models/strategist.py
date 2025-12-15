"""Strategist agent for task prioritization and strategic recommendations."""

from dataclasses import dataclass, field
from datetime import date
from typing import Any, Literal, cast

from src.models.agent import Agent, AgentInput, AgentOutput
from src.models.task import Task
from src.services.priority_calculator import (
    calculate_complexity_score,
    calculate_due_date_score,
    calculate_importance_score,
    calculate_priority_score,
    categorize_priority,
)
from src.services.recommendation_engine import generate_recommendations


@dataclass
class Strategist(Agent):
    """
    AI agent for task prioritization and strategic recommendations.

    The Strategist analyzes tasks and provides:
    - Priority scores (0-100) based on due date, importance, and complexity
    - Priority categories (Low, Medium, High, Urgent)
    - Contextual recommendations (2-3 per task)
    - Workload warnings when overloaded
    """

    interaction_history: list[str] = field(default_factory=list)
    workload_threshold: int = 3

    def __init__(self) -> None:
        """Initialize Strategist agent."""
        super().__init__(name="Strategist", version="1.0.0")
        self.interaction_history = []
        self.workload_threshold = 3

    def process(self, input: AgentInput) -> AgentOutput:
        """
        Process tasks and generate prioritization recommendations.

        Args:
            input: AgentInput with tasks and context (must include current_date)

        Returns:
            AgentOutput with recommendations and metadata
        """
        current_date = input.context.get("current_date", date.today())

        # If no tasks, return empty output
        if not input.tasks:
            return AgentOutput(
                recommendations=[],
                metadata={
                    "task_priorities": {},
                    "workload_warning": None,
                    "calculation_breakdown": {},
                    "agent_version": self.version,
                }
            )

        # Calculate priorities for all tasks
        task_priorities: dict[int, float] = {}
        calculation_breakdown: dict[int, dict[str, Any]] = {}

        for task in input.tasks:
            # Calculate components
            days_until_due = (task.due_date - current_date).days
            due_date_score = calculate_due_date_score(days_until_due)
            importance_score = calculate_importance_score(task.importance)
            complexity_score = calculate_complexity_score(task.description)
            total_score = calculate_priority_score(
                days_until_due, task.importance, task.description
            )

            # Store priority
            task_priorities[task.id] = total_score

            # Update task object
            task.priority_score = total_score
            task.priority_category = cast(
                "Literal['Low', 'Medium', 'High', 'Urgent']",
                categorize_priority(total_score)
            )

            # Store breakdown
            calculation_breakdown[task.id] = {
                "due_date_score": due_date_score,
                "importance_score": importance_score,
                "complexity_score": complexity_score,
                "total_score": total_score,
                "days_until_due": days_until_due,
                "complexity_keywords": self._extract_keywords(task.description),
            }

        # Check for workload warning
        workload_warning = self.detect_workload_warning(input.tasks)

        # Generate high-level recommendations
        recommendations = self._generate_high_level_recommendations(input.tasks)

        return AgentOutput(
            recommendations=recommendations,
            metadata={
                "task_priorities": task_priorities,
                "workload_warning": workload_warning,
                "calculation_breakdown": calculation_breakdown,
                "agent_version": self.version,
            }
        )

    def calculate_priority(self, task: Task, current_date: date) -> float:
        """
        Calculate weighted priority score (0-100).

        Args:
            task: Task to calculate priority for
            current_date: Current date for due date calculation

        Returns:
            Priority score from 0.0 to 100.0
        """
        days_until_due = (task.due_date - current_date).days
        return calculate_priority_score(
            days_until_due, task.importance, task.description
        )

    def categorize_priority(self, score: float) -> str:
        """
        Map priority score to category.

        Args:
            score: Priority score (0-100)

        Returns:
            Category: "Low", "Medium", "High", or "Urgent"
        """
        return categorize_priority(score)

    def analyze_complexity(self, description: str) -> float:
        """
        Analyze task complexity based on description.

        Args:
            description: Task description

        Returns:
            Complexity score from 0.0 to 15.0
        """
        return calculate_complexity_score(description)

    def generate_recommendations(self, task: Task) -> list[str]:
        """
        Generate 2-3 contextual recommendations for a task.

        Args:
            task: Task to generate recommendations for

        Returns:
            List of 2-3 recommendation strings
        """
        return generate_recommendations(task)

    def detect_workload_warning(self, tasks: list[Task]) -> str | None:
        """
        Check if student has heavy workload (3+ High/Urgent tasks).

        Args:
            tasks: List of tasks to analyze

        Returns:
            Warning message if threshold exceeded, otherwise None
        """
        # Count incomplete tasks with high priority (score >= 70)
        high_urgent_count = sum(
            1 for t in tasks
            if t.priority_score >= 70.0 and not t.completed
        )

        if high_urgent_count >= self.workload_threshold:
            return (
                f"⚠️  You have {high_urgent_count} urgent tasks. "
                "Consider focusing on your top 3 priorities first."
            )

        return None

    def _extract_keywords(self, description: str) -> list[str]:
        """
        Extract complexity-related keywords from description.

        Args:
            description: Task description

        Returns:
            List of detected keywords
        """
        desc_lower = description.lower()
        all_keywords = [
            "project", "research", "presentation", "paper", "thesis",
            "assignment", "problem set", "homework", "essay", "lab",
            "reading", "review", "watch", "attend"
        ]

        found_keywords = [kw for kw in all_keywords if kw in desc_lower]
        return found_keywords

    def _generate_high_level_recommendations(self, tasks: list[Task]) -> list[str]:
        """
        Generate high-level recommendations based on overall task situation.

        Args:
            tasks: List of tasks

        Returns:
            List of recommendations
        """
        if not tasks:
            return []

        # Sort by priority
        sorted_tasks = sorted(tasks, key=lambda t: t.priority_score, reverse=True)
        top_task = sorted_tasks[0]

        recommendations = []

        # Recommend focusing on highest priority task
        if top_task.priority_score >= 85.0:
            recommendations.append(
                f"Focus on '{top_task.name}' first (Urgent priority, due in "
                f"{(top_task.due_date - date.today()).days} days)"
            )

        # Add task-specific recommendations for top task
        task_recs = self.generate_recommendations(top_task)
        recommendations.extend(task_recs[:2])  # Add top 2 recommendations

        return recommendations[:3]  # Return max 3 recommendations
