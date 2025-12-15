"""Unit tests for priority calculation algorithm."""

import pytest

from src.services.priority_calculator import (
    calculate_complexity_score,
    calculate_due_date_score,
    calculate_importance_score,
    calculate_priority_score,
    categorize_priority,
)


class TestDueDateScore:
    """Test due date score calculation (50% weight)."""

    def test_due_in_0_days_returns_high_score(self) -> None:
        """Test task due today gets maximum due date score."""
        score = calculate_due_date_score(days_until_due=0)
        assert 45.0 <= score <= 50.0

    def test_due_in_1_day_returns_high_score(self) -> None:
        """Test task due in 1 day gets high score."""
        score = calculate_due_date_score(days_until_due=1)
        assert 45.0 <= score <= 50.0

    def test_due_in_2_days_returns_high_score(self) -> None:
        """Test task due in 2 days gets high score."""
        score = calculate_due_date_score(days_until_due=2)
        assert 45.0 <= score <= 50.0

    def test_due_in_3_to_5_days_returns_medium_high_score(self) -> None:
        """Test tasks due in 3-5 days get medium-high score."""
        for days in [3, 4, 5]:
            score = calculate_due_date_score(days_until_due=days)
            assert 35.0 <= score <= 44.0, f"Failed for {days} days"

    def test_due_in_6_to_10_days_returns_medium_score(self) -> None:
        """Test tasks due in 6-10 days get medium score."""
        for days in [6, 7, 8, 9, 10]:
            score = calculate_due_date_score(days_until_due=days)
            assert 25.0 <= score <= 34.0, f"Failed for {days} days"

    def test_due_in_11_to_20_days_returns_low_medium_score(self) -> None:
        """Test tasks due in 11-20 days get low-medium score."""
        for days in [11, 15, 20]:
            score = calculate_due_date_score(days_until_due=days)
            assert 15.0 <= score <= 24.0, f"Failed for {days} days"

    def test_due_in_21_plus_days_returns_low_score(self) -> None:
        """Test tasks due in 21+ days get low score."""
        for days in [21, 30, 60, 180]:
            score = calculate_due_date_score(days_until_due=days)
            assert 0.0 <= score <= 14.0, f"Failed for {days} days"

    def test_negative_days_treated_as_urgent(self) -> None:
        """Test overdue tasks (negative days) get maximum score."""
        score = calculate_due_date_score(days_until_due=-5)
        assert score == 50.0


class TestImportanceScore:
    """Test importance score calculation (35% weight)."""

    def test_high_importance_returns_high_score(self) -> None:
        """Test High importance gets 30-35 points."""
        score = calculate_importance_score(importance="High")
        assert 30.0 <= score <= 35.0

    def test_medium_importance_returns_medium_score(self) -> None:
        """Test Medium importance gets 15-29 points."""
        score = calculate_importance_score(importance="Medium")
        assert 15.0 <= score <= 29.0

    def test_low_importance_returns_low_score(self) -> None:
        """Test Low importance gets 0-14 points."""
        score = calculate_importance_score(importance="Low")
        assert 0.0 <= score <= 14.0

    def test_invalid_importance_raises_error(self) -> None:
        """Test invalid importance level raises ValueError."""
        with pytest.raises(ValueError, match="Invalid importance"):
            calculate_importance_score(importance="Critical")


class TestComplexityScore:
    """Test complexity score calculation (15% weight)."""

    def test_project_keyword_returns_high_complexity(self) -> None:
        """Test 'project' keyword gives high complexity score."""
        score = calculate_complexity_score(description="Build a final project for class")
        assert 10.0 <= score <= 15.0

    def test_research_keyword_returns_high_complexity(self) -> None:
        """Test 'research' keyword gives high complexity score."""
        score = calculate_complexity_score(description="Research paper on AI")
        assert 10.0 <= score <= 15.0

    def test_presentation_keyword_returns_high_complexity(self) -> None:
        """Test 'presentation' keyword gives high complexity score."""
        score = calculate_complexity_score(description="Prepare presentation slides")
        assert 10.0 <= score <= 15.0

    def test_assignment_keyword_returns_medium_complexity(self) -> None:
        """Test 'assignment' keyword gives medium complexity score."""
        score = calculate_complexity_score(description="Complete homework assignment")
        assert 5.0 <= score <= 9.0

    def test_problem_set_keyword_returns_medium_complexity(self) -> None:
        """Test 'problem set' keywords give medium complexity score."""
        score = calculate_complexity_score(description="Math problem set chapter 5")
        assert 5.0 <= score <= 9.0

    def test_reading_keyword_returns_low_complexity(self) -> None:
        """Test 'reading' keyword gives low complexity score."""
        score = calculate_complexity_score(description="Reading assignment chapter 3")
        assert 0.0 <= score <= 4.0

    def test_review_keyword_returns_low_complexity(self) -> None:
        """Test 'review' keyword gives low complexity score."""
        score = calculate_complexity_score(description="Review lecture notes")
        assert 0.0 <= score <= 4.0

    def test_long_description_increases_complexity(self) -> None:
        """Test description >200 chars gives high complexity."""
        long_desc = "A" * 250
        score = calculate_complexity_score(description=long_desc)
        assert 10.0 <= score <= 15.0

    def test_medium_description_gives_medium_complexity(self) -> None:
        """Test description 50-200 chars gives medium complexity."""
        medium_desc = "A" * 100
        score = calculate_complexity_score(description=medium_desc)
        assert 5.0 <= score <= 9.0

    def test_short_description_gives_low_complexity(self) -> None:
        """Test description <50 chars gives low complexity."""
        short_desc = "Quick task"
        score = calculate_complexity_score(description=short_desc)
        assert 0.0 <= score <= 4.0

    def test_empty_description_gives_minimum_complexity(self) -> None:
        """Test empty description gives minimum complexity score."""
        score = calculate_complexity_score(description="")
        assert 0.0 <= score <= 4.0


class TestPriorityScoreCalculation:
    """Test complete priority score calculation."""

    def test_urgent_task_scores_high(self) -> None:
        """Test task due in 2 days with High importance scores 85-100 (Urgent)."""
        score = calculate_priority_score(
            days_until_due=2,
            importance="High",
            description="Final project presentation"
        )
        assert 85.0 <= score <= 100.0

    def test_low_priority_task_scores_low(self) -> None:
        """Test task due in 21+ days with Low importance scores in Low category (0-39)."""
        score = calculate_priority_score(
            days_until_due=30,
            importance="Low",
            description="Review notes"
        )
        assert 0.0 <= score <= 40.0  # Low category is 0-39, allow small margin

    def test_score_calculation_uses_correct_weights(self) -> None:
        """Test that score calculation uses 50-35-15 weight distribution."""
        # Task with known values
        days = 5  # Should give ~40 points (35-44 range)
        importance = "Medium"  # Should give ~20 points (15-29 range)
        description = "assignment"  # Should give ~7 points (5-9 range)

        score = calculate_priority_score(
            days_until_due=days,
            importance=importance,
            description=description
        )

        # Total should be approximately 40 + 20 + 7 = 67
        assert 60.0 <= score <= 75.0

    def test_score_never_exceeds_100(self) -> None:
        """Test that priority score is capped at 100."""
        score = calculate_priority_score(
            days_until_due=0,
            importance="High",
            description="Major research project presentation"
        )
        assert score <= 100.0

    def test_score_never_below_zero(self) -> None:
        """Test that priority score never goes below 0."""
        score = calculate_priority_score(
            days_until_due=365,
            importance="Low",
            description=""
        )
        assert score >= 0.0


class TestPriorityCategorization:
    """Test priority score to category mapping."""

    def test_score_90_to_100_is_urgent(self) -> None:
        """Test scores 90-100 map to Urgent category."""
        assert categorize_priority(90.0) == "Urgent"
        assert categorize_priority(95.5) == "Urgent"
        assert categorize_priority(100.0) == "Urgent"

    def test_score_70_to_89_is_high(self) -> None:
        """Test scores 70-89 map to High category."""
        assert categorize_priority(70.0) == "High"
        assert categorize_priority(80.0) == "High"
        assert categorize_priority(89.9) == "High"

    def test_score_40_to_69_is_medium(self) -> None:
        """Test scores 40-69 map to Medium category."""
        assert categorize_priority(40.0) == "Medium"
        assert categorize_priority(55.0) == "Medium"
        assert categorize_priority(69.9) == "Medium"

    def test_score_0_to_39_is_low(self) -> None:
        """Test scores 0-39 map to Low category."""
        assert categorize_priority(0.0) == "Low"
        assert categorize_priority(20.0) == "Low"
        assert categorize_priority(39.9) == "Low"

    def test_boundary_scores(self) -> None:
        """Test exact boundary values."""
        assert categorize_priority(39.99) == "Low"
        assert categorize_priority(40.0) == "Medium"
        assert categorize_priority(69.99) == "Medium"
        assert categorize_priority(70.0) == "High"
        assert categorize_priority(89.99) == "High"
        assert categorize_priority(90.0) == "Urgent"


class TestTieBreaking:
    """Test tie-breaking logic when scores are equal."""

    def test_higher_complexity_wins_tie(self) -> None:
        """Test that higher complexity breaks ties."""
        score1 = calculate_priority_score(
            days_until_due=5,
            importance="Medium",
            description="project"  # High complexity
        )
        score2 = calculate_priority_score(
            days_until_due=5,
            importance="Medium",
            description="reading"  # Low complexity
        )
        assert score1 > score2
