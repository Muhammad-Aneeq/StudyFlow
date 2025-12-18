"""
Unit tests for StrategistService - AI Strategist priority calculation algorithm.

Tests the core priority scoring functions following the Phase 1 algorithm:
- Urgency scoring (50% weight): Based on days until due date
- Importance scoring (35% weight): User-defined importance level
- Complexity/Difficulty scoring (15% weight): Based on estimated time and description
- Workload distribution analysis: Course balance for priority adjustments

These tests follow TDD - written before implementation to define expected behavior.
"""

import pytest
from datetime import datetime, timezone, timedelta
from uuid import uuid4

from app.services.strategist import (
    StrategistService,
    PriorityScore,
    calculate_urgency_score,
    calculate_importance_score,
    calculate_difficulty_score,
    calculate_workload_score,
)


class TestCalculateUrgencyScore:
    """Test urgency score calculation (50% weight - due date factor)."""

    def test_overdue_task_gets_maximum_urgency(self):
        """Overdue tasks should receive maximum urgency score."""
        now = datetime.now(timezone.utc)
        due_date = now - timedelta(days=1)  # 1 day overdue

        score = calculate_urgency_score(due_date, now)

        assert score == 1.0, "Overdue tasks should get maximum urgency (1.0)"

    def test_due_today_gets_maximum_urgency(self):
        """Tasks due today should receive near-maximum urgency."""
        now = datetime.now(timezone.utc)
        due_date = now  # Due today (0 days)

        score = calculate_urgency_score(due_date, now)

        assert score == 0.95, "Tasks due today should get 0.95 urgency"

    def test_due_tomorrow_gets_very_high_urgency(self):
        """Tasks due tomorrow should receive very high urgency."""
        now = datetime.now(timezone.utc)
        due_date = now + timedelta(days=1)

        score = calculate_urgency_score(due_date, now)

        assert score == 0.9, "Tasks due tomorrow should get 0.9 urgency"

    def test_due_in_3_days_gets_high_urgency(self):
        """Tasks due within 3 days should receive high urgency."""
        now = datetime.now(timezone.utc)
        due_date = now + timedelta(days=3)

        score = calculate_urgency_score(due_date, now)

        assert score == 0.8, "Tasks due in 3 days should get 0.8 urgency"

    def test_due_in_7_days_gets_moderate_urgency(self):
        """Tasks due within a week should receive moderate urgency."""
        now = datetime.now(timezone.utc)
        due_date = now + timedelta(days=7)

        score = calculate_urgency_score(due_date, now)

        assert score == 0.6, "Tasks due in 7 days should get 0.6 urgency"

    def test_due_in_14_days_gets_lower_urgency(self):
        """Tasks due within 2 weeks should receive lower urgency."""
        now = datetime.now(timezone.utc)
        due_date = now + timedelta(days=14)

        score = calculate_urgency_score(due_date, now)

        assert score == 0.4, "Tasks due in 14 days should get 0.4 urgency"

    def test_due_in_30_days_gets_low_urgency(self):
        """Tasks due far in the future should receive low urgency."""
        now = datetime.now(timezone.utc)
        due_date = now + timedelta(days=30)

        score = calculate_urgency_score(due_date, now)

        assert score == 0.2, "Tasks due in 30+ days should get 0.2 urgency"

    def test_no_due_date_gets_minimum_urgency(self):
        """Tasks without due date should receive minimum urgency."""
        score = calculate_urgency_score(None, datetime.now(timezone.utc))

        assert score == 0.0, "Tasks without due date should get 0.0 urgency"


class TestCalculateImportanceScore:
    """Test importance score calculation (35% weight)."""

    def test_importance_5_gets_maximum_score(self):
        """Importance level 5 should receive maximum score."""
        score = calculate_importance_score(5)
        assert score == 1.0, "Importance 5 should get 1.0 score"

    def test_importance_4_gets_high_score(self):
        """Importance level 4 should receive high score."""
        score = calculate_importance_score(4)
        assert score == 0.8, "Importance 4 should get 0.8 score"

    def test_importance_3_gets_medium_score(self):
        """Importance level 3 should receive medium score."""
        score = calculate_importance_score(3)
        assert score == 0.6, "Importance 3 should get 0.6 score"

    def test_importance_2_gets_low_score(self):
        """Importance level 2 should receive low score."""
        score = calculate_importance_score(2)
        assert score == 0.4, "Importance 2 should get 0.4 score"

    def test_importance_1_gets_minimum_score(self):
        """Importance level 1 should receive minimum score."""
        score = calculate_importance_score(1)
        assert score == 0.2, "Importance 1 should get 0.2 score"

    def test_no_importance_gets_default_medium(self):
        """Tasks without importance should default to medium (3)."""
        score = calculate_importance_score(None)
        assert score == 0.6, "No importance should default to 0.6 (medium)"


class TestCalculateDifficultyScore:
    """Test difficulty score calculation (15% weight - based on estimated time)."""

    def test_very_long_task_gets_maximum_difficulty(self):
        """Tasks requiring 4+ hours should receive maximum difficulty."""
        score = calculate_difficulty_score(estimated_minutes=300)  # 5 hours
        assert score == 1.0, "Tasks over 240 minutes should get 1.0 difficulty"

    def test_long_task_gets_high_difficulty(self):
        """Tasks requiring 2-4 hours should receive high difficulty."""
        score = calculate_difficulty_score(estimated_minutes=180)  # 3 hours
        assert score == 0.8, "Tasks 121-240 minutes should get 0.8 difficulty"

    def test_medium_task_gets_medium_difficulty(self):
        """Tasks requiring 1-2 hours should receive medium difficulty."""
        score = calculate_difficulty_score(estimated_minutes=90)  # 1.5 hours
        assert score == 0.6, "Tasks 61-120 minutes should get 0.6 difficulty"

    def test_short_task_gets_low_difficulty(self):
        """Tasks requiring 30-60 minutes should receive low difficulty."""
        score = calculate_difficulty_score(estimated_minutes=45)
        assert score == 0.4, "Tasks 31-60 minutes should get 0.4 difficulty"

    def test_very_short_task_gets_minimum_difficulty(self):
        """Tasks requiring under 30 minutes should receive minimum difficulty."""
        score = calculate_difficulty_score(estimated_minutes=20)
        assert score == 0.2, "Tasks under 30 minutes should get 0.2 difficulty"

    def test_no_estimate_gets_default_difficulty(self):
        """Tasks without time estimate should default to medium difficulty."""
        score = calculate_difficulty_score(estimated_minutes=None)
        assert score == 0.5, "No estimate should default to 0.5 difficulty"


class TestCalculateWorkloadScore:
    """Test workload distribution calculation (course balance factor)."""

    def test_task_in_heavily_loaded_course_gets_high_score(self):
        """Tasks in courses with many assignments should get higher priority."""
        from app.models.task import Task

        course_id = uuid4()

        # Create 5 tasks for the same course (heavy workload)
        tasks = [
            Task(
                id=uuid4(),
                user_id=uuid4(),
                course_id=course_id,
                title=f"Task {i}",
                completed=False,
                due_date=datetime.now(timezone.utc) + timedelta(days=7),
            )
            for i in range(5)
        ]

        # Add 1 task for a different course
        tasks.append(Task(
            id=uuid4(),
            user_id=uuid4(),
            course_id=uuid4(),
            title="Other course task",
            completed=False,
            due_date=datetime.now(timezone.utc) + timedelta(days=7),
        ))

        target_task = tasks[0]
        score = calculate_workload_score(target_task, tasks)

        assert score == 1.0, "Task in most loaded course should get 1.0 workload score"

    def test_task_in_lightly_loaded_course_gets_lower_score(self):
        """Tasks in courses with few assignments should get lower priority."""
        from app.models.task import Task

        heavy_course = uuid4()
        light_course = uuid4()

        tasks = []
        # Heavy course: 5 tasks
        for i in range(5):
            tasks.append(Task(
                id=uuid4(),
                user_id=uuid4(),
                course_id=heavy_course,
                title=f"Heavy task {i}",
                completed=False,
                due_date=datetime.now(timezone.utc) + timedelta(days=7),
            ))

        # Light course: 1 task
        light_task = Task(
            id=uuid4(),
            user_id=uuid4(),
            course_id=light_course,
            title="Light task",
            completed=False,
            due_date=datetime.now(timezone.utc) + timedelta(days=7),
        )
        tasks.append(light_task)

        score = calculate_workload_score(light_task, tasks)

        assert score == 0.2, "Task in light course should get 0.2 workload score (1/5)"

    def test_task_without_course_gets_default_score(self):
        """Tasks without course assignment should get default medium score."""
        from app.models.task import Task

        tasks = [
            Task(
                id=uuid4(),
                user_id=uuid4(),
                course_id=None,
                title="No course task",
                completed=False,
                due_date=datetime.now(timezone.utc) + timedelta(days=7),
            )
        ]

        score = calculate_workload_score(tasks[0], tasks)

        assert score == 0.5, "Tasks without course should get 0.5 default score"


class TestCalculatePriorityScores:
    """Test complete priority score calculation with weighted factors."""

    def test_urgent_important_difficult_task_gets_very_high_score(self):
        """Task that is urgent, important, and difficult should score very high."""
        from app.models.task import Task

        service = StrategistService()
        now = datetime.now(timezone.utc)

        # Set due date to tomorrow (next day at same time)
        task = Task(
            id=uuid4(),
            user_id=uuid4(),
            course_id=uuid4(),
            title="Critical project due tomorrow",
            description="Major research project",
            due_date=now + timedelta(days=1, hours=1),  # Tomorrow + 1 hour to ensure it's tomorrow
            importance=5,
            estimated_minutes=240,  # 4 hours
            completed=False,
        )

        scores = service.calculate_priority_scores([task])
        priority_score = scores[task.id]

        # Score formula: urgency(40%) + importance(30%) + difficulty(20%) + workload(10%)
        # With tomorrow (1 day): urgency=0.9, importance=1.0, difficulty=1.0, workload=1.0
        # Expected: 0.9*0.4 + 1.0*0.3 + 1.0*0.2 + 1.0*0.1 = 0.36 + 0.3 + 0.2 + 0.1 = 0.96
        assert priority_score.total_score >= 0.85, "Urgent important difficult task should score >= 0.85"
        assert priority_score.urgency_score == 0.9, f"Urgency should be 0.9 (due tomorrow), got {priority_score.urgency_score}"
        assert priority_score.importance_score == 1.0, "Importance should be 1.0 (level 5)"

    def test_far_future_low_importance_easy_task_gets_low_score(self):
        """Task that is far away, unimportant, and easy should score low."""
        from app.models.task import Task

        service = StrategistService()

        task = Task(
            id=uuid4(),
            user_id=uuid4(),
            course_id=None,
            title="Read chapter 1",
            description="Quick reading assignment",
            due_date=datetime.now(timezone.utc) + timedelta(days=30),
            importance=1,
            estimated_minutes=20,
            completed=False,
        )

        scores = service.calculate_priority_scores([task])
        priority_score = scores[task.id]

        # Expected: 0.2*0.4 + 0.2*0.3 + 0.2*0.2 + 0.5*0.1 = 0.08 + 0.06 + 0.04 + 0.05 = 0.23
        assert priority_score.total_score <= 0.3, "Far future low importance easy task should score <= 0.3"


class TestGenerateReasoning:
    """Test AI reasoning generation for recommendations."""

    @pytest.mark.asyncio
    async def test_reasoning_mentions_primary_factor(self):
        """Reasoning should explain the primary factor driving the recommendation."""
        from app.models.task import Task

        service = StrategistService()
        user_id = uuid4()

        # Create urgent task
        task = Task(
            id=uuid4(),
            user_id=user_id,
            course_id=uuid4(),
            title="Final exam study guide",
            description="Complete study guide",
            due_date=datetime.now(timezone.utc) + timedelta(days=1),
            importance=5,
            estimated_minutes=180,
            completed=False,
        )

        recommendations = await service.analyze_tasks(user_id, [task])
        reasoning = recommendations.reasoning

        assert "due" in reasoning.lower() or "deadline" in reasoning.lower() or "urgent" in reasoning.lower() or "tomorrow" in reasoning.lower(), \
            "Reasoning should mention urgency for tasks with imminent deadlines"
        assert len(reasoning) > 20, "Reasoning should be meaningful (not just a few words)"

    @pytest.mark.asyncio
    async def test_reasoning_explains_top_recommendations(self):
        """Reasoning should explain why top tasks are prioritized."""
        from app.models.task import Task

        service = StrategistService()
        user_id = uuid4()

        tasks = [
            Task(
                id=uuid4(),
                user_id=user_id,
                title=f"Task {i}",
                due_date=datetime.now(timezone.utc) + timedelta(days=i+1),
                importance=5-i if 5-i >= 1 else 1,
                estimated_minutes=60,
                completed=False,
            )
            for i in range(5)
        ]

        recommendations = await service.analyze_tasks(user_id, tasks)

        assert len(recommendations.recommendations) > 0, "Should generate recommendations"
        assert len(recommendations.reasoning) > 50, "Reasoning should be comprehensive for multiple tasks"
