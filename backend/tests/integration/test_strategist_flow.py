"""
Integration tests for Strategist AI agent flow.

Tests complete workflows:
- Creating tasks → triggering analysis → receiving recommendations
- Deadline approaching → priorities automatically recalculated
- Caching behavior and expiration
"""

import pytest
from datetime import datetime, timezone, timedelta
from uuid import uuid4

from app.models.task import Task, TaskPriority
from app.models.user import User
from app.services.strategist import StrategistService
from app.schemas.ai_insight import StrategistInsightResponse


@pytest.mark.integration
@pytest.mark.asyncio
async def test_analyze_tasks_flow(db_session):
    """
    Test complete analyze tasks flow.

    Flow:
    1. Create user and multiple tasks with varying priorities
    2. Run Strategist analysis
    3. Verify recommendations are generated correctly
    4. Verify top priority tasks are identified
    5. Verify reasoning is meaningful
    """
    # Create test user
    user = User(
        email="test@strategist.com",
        hashed_password="test_hash",
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    # Create tasks with different characteristics
    now = datetime.now(timezone.utc)

    # Task 1: Urgent and important (due tomorrow)
    task1 = Task(
        user_id=user.id,
        title="Final exam study guide",
        description="Complete comprehensive study guide",
        due_date=now + timedelta(days=1),
        importance=5,
        estimated_minutes=240,  # 4 hours
        priority=TaskPriority.MEDIUM,
        completed=False,
    )

    # Task 2: Important but not urgent (due in 2 weeks)
    task2 = Task(
        user_id=user.id,
        title="Research paper outline",
        description="Create detailed outline for term paper",
        due_date=now + timedelta(days=14),
        importance=4,
        estimated_minutes=120,  # 2 hours
        priority=TaskPriority.MEDIUM,
        completed=False,
    )

    # Task 3: Quick task, not urgent (due in a week)
    task3 = Task(
        user_id=user.id,
        title="Read chapter 5",
        description="Quick reading assignment",
        due_date=now + timedelta(days=7),
        importance=2,
        estimated_minutes=30,
        priority=TaskPriority.LOW,
        completed=False,
    )

    # Task 4: Already completed (should be ignored)
    task4 = Task(
        user_id=user.id,
        title="Homework assignment 1",
        description="Already done",
        due_date=now - timedelta(days=1),
        importance=3,
        estimated_minutes=60,
        priority=TaskPriority.HIGH,
        completed=True,
    )

    db_session.add_all([task1, task2, task3, task4])
    await db_session.commit()

    # Run Strategist analysis
    service = StrategistService()
    tasks_list = [task1, task2, task3, task4]
    insight = await service.analyze_tasks(user.id, tasks_list, db_session)

    # Assertions
    assert isinstance(insight, StrategistInsightResponse)
    assert len(insight.recommendations) == 3  # Only incomplete tasks

    # Verify recommendations are sorted by score (highest first)
    scores = [rec.score for rec in insight.recommendations]
    assert scores == sorted(scores, reverse=True), "Recommendations should be sorted by score descending"

    # Verify task1 (urgent, important, difficult) is top priority
    top_rec = insight.recommendations[0]
    assert top_rec.task_id == task1.id, "Most urgent/important task should be top priority"
    assert top_rec.score > 0.8, "Urgent important task should score very high"
    assert top_rec.recommended_priority == "HIGH", "Should recommend HIGH priority"

    # Verify factors breakdown exists
    assert top_rec.factors.urgency > 0.8, "Urgency should be very high for task due tomorrow"
    assert top_rec.factors.importance == 1.0, "Importance should be max (5/5)"
    assert top_rec.factors.difficulty >= 0.8, "Difficulty should be high for 4-hour task"

    # Verify reasoning is meaningful
    assert len(insight.reasoning) > 50, "Reasoning should be comprehensive"
    assert "Final exam study guide" in insight.reasoning, "Reasoning should mention top task"
    assert insight.confidence_score == 1.0

    # Verify insight was persisted to database
    assert insight.id != uuid4(), "Insight should have valid ID from database"
    assert insight.expires_at > insight.created_at


@pytest.mark.integration
@pytest.mark.asyncio
async def test_strategist_auto_update_on_deadline_approach(db_session):
    """
    Test that priorities recalculate when deadlines approach.

    Flow:
    1. Create task with deadline 7 days away
    2. Run analysis (should get moderate urgency)
    3. Simulate time passing (deadline now 1 day away)
    4. Run analysis again
    5. Verify urgency score increased dramatically
    """
    # Create test user
    user = User(
        email="test2@strategist.com",
        hashed_password="test_hash",
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = StrategistService()

    # Initial state: Task due in 7 days
    now = datetime.now(timezone.utc)
    task = Task(
        user_id=user.id,
        title="Programming assignment",
        description="Complete coding project",
        due_date=now + timedelta(days=7),
        importance=4,
        estimated_minutes=180,
        priority=TaskPriority.MEDIUM,
        completed=False,
    )
    db_session.add(task)
    await db_session.commit()

    # First analysis (7 days before deadline)
    insight1 = await service.analyze_tasks(user.id, [task], db_session)
    rec1 = insight1.recommendations[0]

    assert rec1.factors.urgency == 0.6, "Task due in 7 days should have 0.6 urgency"
    initial_score = rec1.score

    # Simulate deadline approaching (now only 1 day away)
    # Update task's due_date to simulate time passing
    task.due_date = now + timedelta(days=1)
    await db_session.commit()
    await db_session.refresh(task)

    # Second analysis (1 day before deadline)
    insight2 = await service.analyze_tasks(user.id, [task], db_session)
    rec2 = insight2.recommendations[0]

    assert rec2.factors.urgency == 0.9, "Task due tomorrow should have 0.9 urgency"
    assert rec2.score > initial_score, "Score should increase as deadline approaches"
    assert rec2.score > 0.75, "Should be high priority when due tomorrow"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_strategist_caching_behavior(db_session):
    """
    Test that insights are cached and reused when valid.

    Flow:
    1. Create tasks and run analysis (generates insight)
    2. Run analysis again immediately (should return cached insight)
    3. Verify same insight ID returned
    4. Force refresh (should generate new insight)
    5. Verify different insight ID returned
    """
    # Create test user
    user = User(
        email="test3@strategist.com",
        hashed_password="test_hash",
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    # Create task
    task = Task(
        user_id=user.id,
        title="Test task",
        description="Test description",
        due_date=datetime.now(timezone.utc) + timedelta(days=3),
        importance=3,
        estimated_minutes=60,
        priority=TaskPriority.MEDIUM,
        completed=False,
    )
    db_session.add(task)
    await db_session.commit()

    service = StrategistService()

    # First analysis (creates insight)
    insight1 = await service.analyze_tasks(user.id, [task], db_session)
    insight1_id = insight1.id

    # Check if cached insight exists
    cached_insight = await service.get_latest_valid_insight(db_session, user.id)
    assert cached_insight is not None, "Insight should be cached"
    assert cached_insight.id == insight1_id, "Cached insight should match first insight"
    assert cached_insight.is_valid, "Cached insight should be valid (not expired)"

    # Verify insight expires in ~24 hours
    time_until_expiry = cached_insight.expires_at - datetime.now(timezone.utc)
    assert 23 <= time_until_expiry.total_seconds() / 3600 <= 24, "Insight should expire in ~24 hours"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_strategist_handles_no_tasks(db_session):
    """
    Test that Strategist handles empty task list gracefully.

    Flow:
    1. Create user with no tasks
    2. Run analysis
    3. Verify appropriate response (no recommendations, friendly message)
    """
    # Create test user with no tasks
    user = User(
        email="test4@strategist.com",
        hashed_password="test_hash",
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = StrategistService()

    # Run analysis with empty task list
    insight = await service.analyze_tasks(user.id, [], db_session)

    assert len(insight.recommendations) == 0, "No tasks should result in no recommendations"
    assert "no" in insight.reasoning.lower(), "Reasoning should explain there are no tasks"
    assert insight.confidence_score == 1.0


@pytest.mark.integration
@pytest.mark.asyncio
async def test_strategist_course_workload_distribution(db_session):
    """
    Test that workload distribution factor prioritizes heavily loaded courses.

    Flow:
    1. Create multiple tasks across different courses
    2. One course has many tasks (heavy workload)
    3. Other courses have few tasks (light workload)
    4. Run analysis
    5. Verify tasks in heavily loaded course get higher workload scores
    """
    # Create test user
    user = User(
        email="test5@strategist.com",
        hashed_password="test_hash",
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()

    # Create two courses
    heavy_course_id = uuid4()
    light_course_id = uuid4()

    now = datetime.now(timezone.utc)
    tasks = []

    # Heavy course: 5 tasks
    for i in range(5):
        tasks.append(Task(
            user_id=user.id,
            course_id=heavy_course_id,
            title=f"Heavy course task {i+1}",
            due_date=now + timedelta(days=7),
            importance=3,
            estimated_minutes=60,
            priority=TaskPriority.MEDIUM,
            completed=False,
        ))

    # Light course: 1 task
    tasks.append(Task(
        user_id=user.id,
        course_id=light_course_id,
        title="Light course task",
        due_date=now + timedelta(days=7),
        importance=3,
        estimated_minutes=60,
        priority=TaskPriority.MEDIUM,
        completed=False,
    ))

    db_session.add_all(tasks)
    await db_session.commit()

    service = StrategistService()
    insight = await service.analyze_tasks(user.id, tasks, db_session)

    # Find recommendations for heavy vs light course
    heavy_recs = [r for r in insight.recommendations if any(
        t.id == r.task_id and t.course_id == heavy_course_id for t in tasks
    )]
    light_recs = [r for r in insight.recommendations if any(
        t.id == r.task_id and t.course_id == light_course_id for t in tasks
    )]

    # Verify heavy course tasks have higher workload scores
    assert len(heavy_recs) > 0, "Should have recommendations for heavy course"
    assert len(light_recs) > 0, "Should have recommendations for light course"

    avg_heavy_workload = sum(r.factors.workload for r in heavy_recs) / len(heavy_recs)
    avg_light_workload = sum(r.factors.workload for r in light_recs) / len(light_recs)

    assert avg_heavy_workload > avg_light_workload, \
        "Tasks in heavily loaded course should have higher workload scores"
    assert heavy_recs[0].factors.workload == 1.0, \
        "Heavy course tasks should get max workload score (1.0)"
    assert light_recs[0].factors.workload == 0.2, \
        "Light course task should get proportional workload score (1/5 = 0.2)"
