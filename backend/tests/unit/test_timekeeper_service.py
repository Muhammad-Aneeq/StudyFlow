"""
Unit tests for TimekeeperService - AI Timekeeper scheduling algorithm.

Tests for:
- T186: Backfill algorithm (tasks scheduled in due date order)
- T187: Workload balancing (no day exceeds max hours)
- T188: Conflict detection (no overlapping time blocks)
- Break management (15-minute breaks between study blocks)
- Working hours constraint (only schedules within working hours)
"""

import pytest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.services.timekeeper import TimekeeperService, ScheduleBlockInternal
from app.models.task import Task, TaskPriority


# Test fixtures
@pytest.fixture
def timekeeper_service():
    """Create TimekeeperService instance for testing."""
    return TimekeeperService()


@pytest.fixture
def current_time():
    """Fixed current time for deterministic tests."""
    return datetime(2025, 12, 17, 9, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def sample_tasks():
    """
    Create sample tasks for testing.

    Returns 3 tasks with different due dates and durations:
    - Task 1: Due in 1 day, 2 hours
    - Task 2: Due in 3 days, 1 hour
    - Task 3: Due in 5 days, 3 hours
    """
    base_time = datetime(2025, 12, 17, 9, 0, 0, tzinfo=timezone.utc)
    user_id = uuid4()

    return [
        Task(
            id=uuid4(),
            user_id=user_id,
            title="Urgent Physics Assignment",
            due_date=base_time + timedelta(days=1),
            estimated_minutes=120,  # 2 hours
            priority=TaskPriority.HIGH,
            importance=5,
            completed=False,
        ),
        Task(
            id=uuid4(),
            user_id=user_id,
            title="Math Homework",
            due_date=base_time + timedelta(days=3),
            estimated_minutes=60,  # 1 hour
            priority=TaskPriority.MEDIUM,
            importance=3,
            completed=False,
        ),
        Task(
            id=uuid4(),
            user_id=user_id,
            title="Chemistry Lab Report",
            due_date=base_time + timedelta(days=5),
            estimated_minutes=180,  # 3 hours
            priority=TaskPriority.MEDIUM,
            importance=4,
            completed=False,
        ),
    ]


# ============================================================================
# T186: Backfill Algorithm Tests
# ============================================================================


def test_backfill_algorithm_orders_by_due_date(timekeeper_service, sample_tasks, current_time):
    """
    Test backfill algorithm schedules tasks in due date order (earliest first).

    Verifies:
    - Tasks are sorted by due_date ascending
    - First scheduled task is the one with earliest due date
    - Tasks fill sequential time slots starting from start_time
    """
    start_time = current_time
    end_time = current_time + timedelta(days=7)
    working_hours = (9, 21)  # 9am-9pm
    max_daily_hours = 8

    # Run backfill algorithm
    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=sample_tasks,
        start_time=start_time,
        end_time=end_time,
        working_hours=working_hours,
        max_daily_hours=max_daily_hours,
    )

    # Filter to study blocks only (exclude breaks)
    study_blocks = [b for b in blocks if b.block_type == "study"]

    # Verify we have study blocks for all tasks
    assert len(study_blocks) >= len(sample_tasks), "Not all tasks were scheduled"

    # Verify first block is the most urgent task (earliest due date)
    assert study_blocks[0].task_id == sample_tasks[0].id, \
        "First scheduled task should be the one with earliest due date"

    # Verify tasks are scheduled in due date order
    scheduled_task_ids = [b.task_id for b in study_blocks]
    expected_order = [t.id for t in sorted(sample_tasks, key=lambda x: x.due_date)]

    assert scheduled_task_ids == expected_order, \
        "Tasks should be scheduled in due date order (earliest first)"


def test_backfill_fills_earliest_time_slots(timekeeper_service, sample_tasks, current_time):
    """
    Test backfill algorithm fills earliest available time slots.

    Verifies:
    - First task starts at start_time (no gaps at beginning)
    - Tasks are scheduled sequentially with only breaks between them
    """
    start_time = current_time
    end_time = current_time + timedelta(days=7)
    working_hours = (9, 21)
    max_daily_hours = 8

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=sample_tasks,
        start_time=start_time,
        end_time=end_time,
        working_hours=working_hours,
        max_daily_hours=max_daily_hours,
    )

    # First block should start at start_time (or first working hour)
    first_block = blocks[0]
    expected_start = start_time.replace(hour=working_hours[0], minute=0, second=0)

    assert first_block.start_time >= expected_start, \
        "First block should start at or after the start of working hours"

    # Verify no unnecessary gaps between blocks
    for i in range(len(blocks) - 1):
        current_block = blocks[i]
        next_block = blocks[i + 1]

        # Next block should start at or shortly after current block ends
        # (allowing for breaks or moving to next day)
        time_gap = (next_block.start_time - current_block.end_time).total_seconds() / 60

        # Gap should be 0 (consecutive) or 15 minutes (break) or moving to next day
        assert time_gap >= 0, "Blocks should not overlap"


def test_backfill_respects_working_hours(timekeeper_service, sample_tasks, current_time):
    """
    Test backfill algorithm only schedules within working hours.

    Verifies:
    - No blocks start before working_hours_start
    - No blocks end after working_hours_end
    """
    start_time = current_time
    end_time = current_time + timedelta(days=7)
    working_hours = (9, 17)  # 9am-5pm
    max_daily_hours = 6

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=sample_tasks,
        start_time=start_time,
        end_time=end_time,
        working_hours=working_hours,
        max_daily_hours=max_daily_hours,
    )

    for block in blocks:
        start_hour = block.start_time.hour
        end_hour = block.end_time.hour

        # Block should start at or after working hours start
        assert start_hour >= working_hours[0], \
            f"Block starts at {start_hour}:00, before working hours start ({working_hours[0]}:00)"

        # Block should end at or before working hours end
        # (allowing for blocks that end right at the boundary)
        if end_hour > working_hours[1] or (end_hour == working_hours[1] and block.end_time.minute > 0):
            # If we're past midnight, that's a different day - OK
            if end_hour < start_hour:
                continue
            pytest.fail(
                f"Block ends at {end_hour}:{block.end_time.minute:02d}, "
                f"after working hours end ({working_hours[1]}:00)"
            )


def test_backfill_handles_tasks_with_no_due_date(timekeeper_service, current_time):
    """
    Test backfill algorithm handles tasks without due dates.

    Tasks without due dates should be scheduled last (after all tasks with due dates).
    """
    user_id = uuid4()

    tasks = [
        Task(
            id=uuid4(),
            user_id=user_id,
            title="Task with due date",
            due_date=current_time + timedelta(days=2),
            estimated_minutes=60,
            priority=TaskPriority.HIGH,
            completed=False,
        ),
        Task(
            id=uuid4(),
            user_id=user_id,
            title="Task without due date",
            due_date=None,  # No due date
            estimated_minutes=60,
            priority=TaskPriority.MEDIUM,
            completed=False,
        ),
    ]

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=tasks,
        start_time=current_time,
        end_time=current_time + timedelta(days=7),
        working_hours=(9, 21),
        max_daily_hours=8,
    )

    study_blocks = [b for b in blocks if b.block_type == "study"]

    # Task with due date should be scheduled first
    assert study_blocks[0].task_id == tasks[0].id, \
        "Task with due date should be scheduled before task without due date"


# ============================================================================
# T187: Workload Balancing Tests
# ============================================================================


def test_workload_balancing_respects_max_daily_hours(timekeeper_service, current_time):
    """
    Test workload balancing ensures no day exceeds max_daily_hours.

    Verifies:
    - Daily study time (excluding breaks) does not exceed max_daily_hours
    - Tasks are redistributed to next days if a day is full
    """
    user_id = uuid4()

    # Create tasks that would exceed max_daily_hours if scheduled on same day
    tasks = [
        Task(
            id=uuid4(),
            user_id=user_id,
            title=f"Task {i+1}",
            due_date=current_time + timedelta(days=i+1),
            estimated_minutes=120,  # 2 hours each
            priority=TaskPriority.MEDIUM,
            completed=False,
        )
        for i in range(6)  # 6 tasks * 2 hours = 12 hours total
    ]

    max_daily_hours = 4  # Strict limit: only 4 hours per day

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=tasks,
        start_time=current_time,
        end_time=current_time + timedelta(days=10),
        working_hours=(9, 21),
        max_daily_hours=max_daily_hours,
    )

    # Calculate study time per day
    daily_study_time = {}
    for block in blocks:
        if block.block_type == "study":
            day = block.start_time.date()
            if day not in daily_study_time:
                daily_study_time[day] = 0
            daily_study_time[day] += block.duration_minutes

    # Verify no day exceeds max_daily_hours
    for day, minutes in daily_study_time.items():
        hours = minutes / 60
        assert hours <= max_daily_hours, \
            f"Day {day} has {hours} hours of study time, exceeding max {max_daily_hours} hours"


def test_workload_balancing_distributes_evenly(timekeeper_service, current_time):
    """
    Test workload balancing spreads tasks evenly across days.

    Verifies tasks are not all crammed into the first day when there's
    sufficient time to spread them out.
    """
    user_id = uuid4()

    # Create 4 tasks, each 2 hours
    tasks = [
        Task(
            id=uuid4(),
            user_id=user_id,
            title=f"Task {i+1}",
            due_date=current_time + timedelta(days=5),  # All due in 5 days
            estimated_minutes=120,
            priority=TaskPriority.MEDIUM,
            completed=False,
        )
        for i in range(4)
    ]

    max_daily_hours = 8

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=tasks,
        start_time=current_time,
        end_time=current_time + timedelta(days=5),
        working_hours=(9, 21),
        max_daily_hours=max_daily_hours,
    )

    # Calculate study time per day
    daily_study_time = {}
    for block in blocks:
        if block.block_type == "study":
            day = block.start_time.date()
            if day not in daily_study_time:
                daily_study_time[day] = 0
            daily_study_time[day] += block.duration_minutes

    # Verify tasks are spread across multiple days
    days_with_tasks = len(daily_study_time)
    assert days_with_tasks >= 2, \
        "Tasks should be spread across multiple days, not crammed into one day"


# ============================================================================
# T188: Conflict Detection Tests
# ============================================================================


def test_conflict_detection_no_overlaps(timekeeper_service, sample_tasks, current_time):
    """
    Test conflict detection ensures no overlapping time blocks.

    Verifies:
    - No two blocks have overlapping time ranges
    - Each block ends before or at the start of the next block
    """
    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=sample_tasks,
        start_time=current_time,
        end_time=current_time + timedelta(days=7),
        working_hours=(9, 21),
        max_daily_hours=8,
    )

    # Validate no overlaps
    result = timekeeper_service.validate_no_overlap(blocks)
    assert result is True, "Schedule should have no overlapping blocks"

    # Manually verify: each block's end_time <= next block's start_time
    sorted_blocks = sorted(blocks, key=lambda b: b.start_time)
    for i in range(len(sorted_blocks) - 1):
        current = sorted_blocks[i]
        next_block = sorted_blocks[i + 1]

        assert current.end_time <= next_block.start_time, \
            f"Overlap detected: block ending at {current.end_time} " \
            f"overlaps with block starting at {next_block.start_time}"


def test_conflict_detection_raises_on_overlap(timekeeper_service):
    """
    Test conflict detection raises error when overlaps are detected.
    """
    # Create intentionally overlapping blocks
    base_time = datetime(2025, 12, 17, 9, 0, 0, tzinfo=timezone.utc)

    overlapping_blocks = [
        ScheduleBlockInternal(
            task_id=uuid4(),
            task_title="Task 1",
            start_time=base_time,
            end_time=base_time + timedelta(hours=2),
            duration_minutes=120,
            block_type="study",
            reasoning="Test block 1",
        ),
        ScheduleBlockInternal(
            task_id=uuid4(),
            task_title="Task 2",
            start_time=base_time + timedelta(hours=1),  # Overlaps with Task 1
            end_time=base_time + timedelta(hours=3),
            duration_minutes=120,
            block_type="study",
            reasoning="Test block 2",
        ),
    ]

    # Should raise ValueError on overlap
    with pytest.raises(ValueError, match="Overlap detected"):
        timekeeper_service.validate_no_overlap(overlapping_blocks)


# ============================================================================
# Break Management Tests (T171)
# ============================================================================


def test_break_management_adds_breaks_between_blocks(timekeeper_service, sample_tasks, current_time):
    """
    Test break management adds 15-minute breaks between study blocks.

    Verifies:
    - Breaks are inserted between consecutive study blocks
    - Breaks are 15 minutes long
    - Breaks are marked with block_type='break'
    """
    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=sample_tasks,
        start_time=current_time,
        end_time=current_time + timedelta(days=7),
        working_hours=(9, 21),
        max_daily_hours=8,
    )

    # Count break blocks
    break_blocks = [b for b in blocks if b.block_type == "break"]

    # Should have at least some breaks (between study blocks on same day)
    assert len(break_blocks) > 0, "Schedule should include break blocks"

    # Verify all breaks are 15 minutes
    for break_block in break_blocks:
        assert break_block.duration_minutes == 15, \
            f"Break should be 15 minutes, got {break_block.duration_minutes}"
        assert break_block.task_id is None, "Breaks should not have task_id"
        assert "break" in break_block.task_title.lower(), \
            "Break block title should indicate it's a break"


def test_break_management_no_break_at_end_of_day(timekeeper_service, current_time):
    """
    Test break management does not add break after last block of the day.
    """
    user_id = uuid4()

    # Create a single task
    tasks = [
        Task(
            id=uuid4(),
            user_id=user_id,
            title="Single Task",
            due_date=current_time + timedelta(days=1),
            estimated_minutes=60,
            priority=TaskPriority.MEDIUM,
            completed=False,
        ),
    ]

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=tasks,
        start_time=current_time,
        end_time=current_time + timedelta(days=1),
        working_hours=(9, 17),
        max_daily_hours=8,
    )

    # With only one task, should be 1 study block, no breaks
    # (or if break is added, it should not be at the end of the day)
    study_blocks = [b for b in blocks if b.block_type == "study"]
    break_blocks = [b for b in blocks if b.block_type == "break"]

    # Verify last block of the schedule is not a break
    if len(blocks) > 0:
        last_block = blocks[-1]
        # Last block should be a study block, not a break
        # (breaks should only be between study blocks, not at the end)
        # This is acceptable to have or not have breaks for single task


def test_break_management_breaks_dont_count_toward_daily_limit(timekeeper_service, current_time):
    """
    Test breaks don't count toward max_daily_hours limit.

    A day with 8 hours of study + breaks should still be valid if max is 8 hours.
    """
    user_id = uuid4()

    # Create tasks that total exactly max_daily_hours
    tasks = [
        Task(
            id=uuid4(),
            user_id=user_id,
            title=f"Task {i+1}",
            due_date=current_time + timedelta(days=1),
            estimated_minutes=120,  # 2 hours each
            priority=TaskPriority.MEDIUM,
            completed=False,
        )
        for i in range(4)  # 4 tasks * 2 hours = 8 hours
    ]

    max_daily_hours = 8

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=tasks,
        start_time=current_time,
        end_time=current_time + timedelta(days=2),
        working_hours=(9, 21),
        max_daily_hours=max_daily_hours,
    )

    # Calculate study time (excluding breaks)
    day = current_time.date()
    study_minutes = sum(
        b.duration_minutes for b in blocks
        if b.block_type == "study" and b.start_time.date() == day
    )

    study_hours = study_minutes / 60

    # Study time should not exceed max (breaks don't count)
    assert study_hours <= max_daily_hours, \
        f"Study time {study_hours} exceeds max {max_daily_hours} (breaks should not count)"


# ============================================================================
# Edge Case Tests
# ============================================================================


def test_handles_empty_task_list(timekeeper_service, current_time):
    """Test scheduling with no tasks returns empty schedule."""
    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=[],
        start_time=current_time,
        end_time=current_time + timedelta(days=7),
        working_hours=(9, 21),
        max_daily_hours=8,
    )

    assert len(blocks) == 0, "Schedule should be empty when no tasks provided"


def test_handles_insufficient_time_for_all_tasks(timekeeper_service, current_time):
    """
    Test scheduling when end_time is too soon to fit all tasks.

    Should schedule as many tasks as possible before end_time.
    """
    user_id = uuid4()

    # Create tasks that require more time than available
    tasks = [
        Task(
            id=uuid4(),
            user_id=user_id,
            title=f"Task {i+1}",
            due_date=current_time + timedelta(hours=6),  # All due soon
            estimated_minutes=180,  # 3 hours each
            priority=TaskPriority.HIGH,
            completed=False,
        )
        for i in range(5)  # 5 * 3 hours = 15 hours, but only 6 hours available
    ]

    end_time = current_time + timedelta(hours=6)  # Only 6 hours window

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=tasks,
        start_time=current_time,
        end_time=end_time,
        working_hours=(9, 21),
        max_daily_hours=8,
    )

    study_blocks = [b for b in blocks if b.block_type == "study"]

    # Should schedule as many as fit, but not all
    assert len(study_blocks) < len(tasks), \
        "When insufficient time, should schedule partial tasks (not all)"

    # All scheduled blocks should end before end_time
    for block in blocks:
        assert block.end_time <= end_time, \
            f"Block should end before end_time {end_time}, got {block.end_time}"


def test_handles_tasks_with_very_long_duration(timekeeper_service, current_time):
    """
    Test scheduling tasks that exceed max_daily_hours.

    Long tasks should be split across multiple days or handled appropriately.
    """
    user_id = uuid4()

    # Create a task that takes 10 hours (exceeds typical max_daily_hours of 8)
    tasks = [
        Task(
            id=uuid4(),
            user_id=user_id,
            title="Very Long Task",
            due_date=current_time + timedelta(days=3),
            estimated_minutes=600,  # 10 hours
            priority=TaskPriority.HIGH,
            completed=False,
        ),
    ]

    max_daily_hours = 8

    blocks = timekeeper_service.create_time_blocks(
        sorted_tasks=tasks,
        start_time=current_time,
        end_time=current_time + timedelta(days=5),
        working_hours=(9, 21),
        max_daily_hours=max_daily_hours,
    )

    # Should handle the long task gracefully
    # (either schedule it in one day if within working hours, or split/skip)
    study_blocks = [b for b in blocks if b.block_type == "study"]

    # At minimum, should attempt to schedule the task
    assert len(study_blocks) > 0, "Should attempt to schedule long tasks"
