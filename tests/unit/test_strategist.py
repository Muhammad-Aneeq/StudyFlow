"""Unit tests for Strategist agent."""

from datetime import date, timedelta

import pytest

from src.models.agent import AgentInput, AgentOutput
from src.models.strategist import Strategist
from src.models.task import Task


@pytest.fixture
def strategist() -> Strategist:
    """Create a Strategist agent instance."""
    return Strategist()


@pytest.fixture
def sample_tasks() -> list[Task]:
    """Create sample tasks for testing."""
    return [
        Task(
            id=1,
            name="CS 101 Final Project",
            course="Computer Science",
            due_date=date.today() + timedelta(days=3),
            description="Build a web application with database",
            importance="High"
        ),
        Task(
            id=2,
            name="Math Homework",
            course="Calculus",
            due_date=date.today() + timedelta(days=10),
            description="Problems 1-20",
            importance="Medium"
        ),
        Task(
            id=3,
            name="History Reading",
            course="History",
            due_date=date.today() + timedelta(days=30),
            description="Read chapter 5",
            importance="Low"
        ),
    ]


class TestStrategistInitialization:
    """Test Strategist agent initialization."""

    def test_strategist_creation(self, strategist: Strategist) -> None:
        """Test that Strategist can be instantiated."""
        assert strategist.name == "Strategist"
        assert strategist.version == "1.0.0"

    def test_strategist_has_default_workload_threshold(self, strategist: Strategist) -> None:
        """Test that Strategist has default workload threshold of 3."""
        assert strategist.workload_threshold == 3

    def test_strategist_has_interaction_history(self, strategist: Strategist) -> None:
        """Test that Strategist initializes with empty interaction history."""
        assert strategist.interaction_history == []


class TestStrategistProcess:
    """Test Strategist.process method."""

    def test_process_returns_agent_output(
        self, strategist: Strategist, sample_tasks: list[Task]
    ) -> None:
        """Test that process returns valid AgentOutput."""
        agent_input = AgentInput(
            tasks=sample_tasks,
            context={"current_date": date.today()}
        )

        output = strategist.process(agent_input)

        assert isinstance(output, AgentOutput)
        assert isinstance(output.recommendations, list)
        assert isinstance(output.metadata, dict)

    def test_process_with_empty_task_list(self, strategist: Strategist) -> None:
        """Test process with no tasks."""
        agent_input = AgentInput(
            tasks=[],
            context={"current_date": date.today()}
        )

        output = strategist.process(agent_input)

        assert isinstance(output, AgentOutput)
        assert len(output.recommendations) == 0

    def test_process_calculates_priorities(
        self, strategist: Strategist, sample_tasks: list[Task]
    ) -> None:
        """Test that process calculates priority scores for all tasks."""
        agent_input = AgentInput(
            tasks=sample_tasks,
            context={"current_date": date.today()}
        )

        output = strategist.process(agent_input)

        # Check that metadata contains task_priorities
        assert "task_priorities" in output.metadata
        task_priorities = output.metadata["task_priorities"]

        # All tasks should have priority scores
        assert len(task_priorities) == len(sample_tasks)
        for task in sample_tasks:
            assert task.id in task_priorities
            assert 0.0 <= task_priorities[task.id] <= 100.0

    def test_process_provides_calculation_breakdown(
        self, strategist: Strategist, sample_tasks: list[Task]
    ) -> None:
        """Test that process provides detailed calculation breakdown."""
        agent_input = AgentInput(
            tasks=sample_tasks,
            context={"current_date": date.today()}
        )

        output = strategist.process(agent_input)

        # Check calculation breakdown exists
        assert "calculation_breakdown" in output.metadata
        breakdown = output.metadata["calculation_breakdown"]

        # Check breakdown for first task
        task_1_breakdown = breakdown[1]
        assert "due_date_score" in task_1_breakdown
        assert "importance_score" in task_1_breakdown
        assert "complexity_score" in task_1_breakdown
        assert "total_score" in task_1_breakdown
        assert "days_until_due" in task_1_breakdown

        # Validate score ranges
        assert 0.0 <= task_1_breakdown["due_date_score"] <= 50.0
        assert 0.0 <= task_1_breakdown["importance_score"] <= 35.0
        assert 0.0 <= task_1_breakdown["complexity_score"] <= 15.0
        assert 0.0 <= task_1_breakdown["total_score"] <= 100.0


class TestCalculatePriority:
    """Test Strategist.calculate_priority method."""

    def test_calculate_priority_for_urgent_task(self, strategist: Strategist) -> None:
        """Test priority calculation for urgent task."""
        task = Task(
            id=1,
            name="Urgent Task",
            course="Course",
            due_date=date.today() + timedelta(days=1),
            description="Important project",
            importance="High"
        )

        score = strategist.calculate_priority(task, date.today())

        assert 85.0 <= score <= 100.0

    def test_calculate_priority_for_low_priority_task(self, strategist: Strategist) -> None:
        """Test priority calculation for low priority task."""
        task = Task(
            id=1,
            name="Low Priority Task",
            course="Course",
            due_date=date.today() + timedelta(days=30),
            description="Simple reading",
            importance="Low"
        )

        score = strategist.calculate_priority(task, date.today())

        assert 0.0 <= score <= 40.0


class TestCategorizePriority:
    """Test Strategist.categorize_priority method."""

    def test_categorize_urgent(self, strategist: Strategist) -> None:
        """Test categorization of urgent priorities."""
        assert strategist.categorize_priority(95.0) == "Urgent"
        assert strategist.categorize_priority(90.0) == "Urgent"

    def test_categorize_high(self, strategist: Strategist) -> None:
        """Test categorization of high priorities."""
        assert strategist.categorize_priority(85.0) == "High"
        assert strategist.categorize_priority(70.0) == "High"

    def test_categorize_medium(self, strategist: Strategist) -> None:
        """Test categorization of medium priorities."""
        assert strategist.categorize_priority(55.0) == "Medium"
        assert strategist.categorize_priority(40.0) == "Medium"

    def test_categorize_low(self, strategist: Strategist) -> None:
        """Test categorization of low priorities."""
        assert strategist.categorize_priority(20.0) == "Low"
        assert strategist.categorize_priority(0.0) == "Low"


class TestAnalyzeComplexity:
    """Test Strategist.analyze_complexity method."""

    def test_analyze_complexity_for_project(self, strategist: Strategist) -> None:
        """Test complexity analysis for project."""
        score = strategist.analyze_complexity("Build a final project")
        assert 10.0 <= score <= 15.0

    def test_analyze_complexity_for_simple_task(self, strategist: Strategist) -> None:
        """Test complexity analysis for simple task."""
        score = strategist.analyze_complexity("Quick review")
        assert 0.0 <= score <= 4.0


class TestGenerateRecommendations:
    """Test Strategist.generate_recommendations method."""

    def test_generate_recommendations_returns_list(self, strategist: Strategist) -> None:
        """Test that recommendations are returned as a list."""
        task = Task(
            id=1,
            name="Final Exam",
            course="CS 101",
            due_date=date.today() + timedelta(days=3),
            description="Study for exam",
            importance="High"
        )

        recommendations = strategist.generate_recommendations(task)

        assert isinstance(recommendations, list)
        assert 2 <= len(recommendations) <= 3

    def test_recommendations_are_strings(self, strategist: Strategist) -> None:
        """Test that all recommendations are non-empty strings."""
        task = Task(
            id=1,
            name="Project",
            course="CS 101",
            due_date=date.today() + timedelta(days=7),
            description="Build project",
            importance="High"
        )

        recommendations = strategist.generate_recommendations(task)

        for rec in recommendations:
            assert isinstance(rec, str)
            assert len(rec) > 0


class TestDetectWorkloadWarning:
    """Test Strategist.detect_workload_warning method."""

    def test_no_warning_for_few_high_priority_tasks(self, strategist: Strategist) -> None:
        """Test no warning when fewer than 3 high-priority tasks."""
        tasks = [
            Task(
                id=1,
                name="Task 1",
                course="Course",
                due_date=date.today() + timedelta(days=1),
                description="desc",
                importance="High",
                priority_score=85.0
            ),
            Task(
                id=2,
                name="Task 2",
                course="Course",
                due_date=date.today() + timedelta(days=10),
                description="desc",
                importance="Low",
                priority_score=20.0
            ),
        ]

        warning = strategist.detect_workload_warning(tasks)
        assert warning is None

    def test_warning_for_three_high_priority_tasks(self, strategist: Strategist) -> None:
        """Test warning triggered when 3+ high-priority tasks exist."""
        tasks = [
            Task(
                id=i,
                name=f"Task {i}",
                course="Course",
                due_date=date.today() + timedelta(days=i),
                description="desc",
                importance="High",
                priority_score=85.0
            )
            for i in range(1, 4)
        ]

        warning = strategist.detect_workload_warning(tasks)
        assert warning is not None
        assert "3" in warning
        assert "urgent" in warning.lower() or "high" in warning.lower()

    def test_warning_ignores_completed_tasks(self, strategist: Strategist) -> None:
        """Test that completed tasks don't count toward workload warning."""
        tasks = [
            Task(
                id=1,
                name="Task 1",
                course="Course",
                due_date=date.today() + timedelta(days=1),
                description="desc",
                importance="High",
                priority_score=85.0,
                completed=True  # Completed
            ),
            Task(
                id=2,
                name="Task 2",
                course="Course",
                due_date=date.today() + timedelta(days=2),
                description="desc",
                importance="High",
                priority_score=85.0,
                completed=True  # Completed
            ),
            Task(
                id=3,
                name="Task 3",
                course="Course",
                due_date=date.today() + timedelta(days=3),
                description="desc",
                importance="High",
                priority_score=85.0
            ),
        ]

        # Only 1 incomplete high-priority task, so no warning
        warning = strategist.detect_workload_warning(tasks)
        assert warning is None
