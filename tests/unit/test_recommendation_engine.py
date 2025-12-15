"""Unit tests for recommendation engine."""

from datetime import date, timedelta

from src.models.task import Task
from src.services.recommendation_engine import (
    detect_task_type,
    generate_encouragement,
    generate_recommendations,
)


class TestTaskTypeDetection:
    """Test task type detection from keywords."""

    def test_detect_exam_task(self) -> None:
        """Test detection of exam tasks."""
        assert detect_task_type("Study for final exam") == "exam"
        assert detect_task_type("Midterm EXAM preparation") == "exam"
        assert detect_task_type("Take the test") == "exam"

    def test_detect_project_task(self) -> None:
        """Test detection of project tasks."""
        assert detect_task_type("Build final project") == "project"
        assert detect_task_type("Complete group PROJECT") == "project"
        assert detect_task_type("Work on capstone") == "project"

    def test_detect_assignment_task(self) -> None:
        """Test detection of assignment tasks."""
        assert detect_task_type("Homework assignment") == "assignment"
        assert detect_task_type("Complete problem set") == "assignment"
        assert detect_task_type("Submit essay") == "assignment"

    def test_detect_reading_task(self) -> None:
        """Test detection of reading tasks."""
        assert detect_task_type("Read chapter 5") == "reading"
        assert detect_task_type("Reading assignment") == "reading"
        assert detect_task_type("Review textbook") == "reading"

    def test_detect_general_task(self) -> None:
        """Test generic tasks default to 'general' type."""
        assert detect_task_type("Attend office hours") == "general"
        assert detect_task_type("Email professor") == "general"
        assert detect_task_type("Prepare notes") == "general"

    def test_case_insensitive_detection(self) -> None:
        """Test that keyword detection is case-insensitive."""
        assert detect_task_type("EXAM preparation") == "exam"
        assert detect_task_type("PrOjEcT work") == "project"
        assert detect_task_type("ReAdInG chapter") == "reading"


class TestGenerateRecommendations:
    """Test recommendation generation based on task type."""

    def test_exam_recommendations_count(self) -> None:
        """Test exam tasks receive 2-3 recommendations."""
        task = Task(
            id=1,
            name="Final Exam",
            course="CS 101",
            due_date=date.today() + timedelta(days=3),
            description="Study for final exam",
            importance="High"
        )
        recommendations = generate_recommendations(task)
        assert 2 <= len(recommendations) <= 3

    def test_exam_recommendations_content(self) -> None:
        """Test exam recommendations contain study-related advice."""
        task = Task(
            id=1,
            name="Final Exam",
            course="CS 101",
            due_date=date.today() + timedelta(days=3),
            description="Study for final exam",
            importance="High"
        )
        recommendations = generate_recommendations(task)

        # Join all recommendations to check for keywords
        all_text = " ".join(recommendations).lower()
        assert any(keyword in all_text for keyword in ["study", "review", "practice", "notes"])

    def test_project_recommendations_count(self) -> None:
        """Test project tasks receive 2-3 recommendations."""
        task = Task(
            id=1,
            name="Final Project",
            course="CS 101",
            due_date=date.today() + timedelta(days=7),
            description="Build a web application project",
            importance="High"
        )
        recommendations = generate_recommendations(task)
        assert 2 <= len(recommendations) <= 3

    def test_project_recommendations_mention_milestones(self) -> None:
        """Test project recommendations mention planning/milestones."""
        task = Task(
            id=1,
            name="Final Project",
            course="CS 101",
            due_date=date.today() + timedelta(days=7),
            description="Build a web application project",
            importance="High"
        )
        recommendations = generate_recommendations(task)

        all_text = " ".join(recommendations).lower()
        assert any(keyword in all_text for keyword in ["milestone", "plan", "break", "step"])

    def test_assignment_recommendations_count(self) -> None:
        """Test assignment tasks receive 2-3 recommendations."""
        task = Task(
            id=1,
            name="Homework",
            course="Math",
            due_date=date.today() + timedelta(days=2),
            description="Complete homework assignment",
            importance="Medium"
        )
        recommendations = generate_recommendations(task)
        assert 2 <= len(recommendations) <= 3

    def test_reading_recommendations_count(self) -> None:
        """Test reading tasks receive 2-3 recommendations."""
        task = Task(
            id=1,
            name="Chapter Reading",
            course="History",
            due_date=date.today() + timedelta(days=5),
            description="Read textbook chapter 5",
            importance="Low"
        )
        recommendations = generate_recommendations(task)
        assert 2 <= len(recommendations) <= 3

    def test_general_recommendations_count(self) -> None:
        """Test general tasks receive 2-3 recommendations."""
        task = Task(
            id=1,
            name="Meeting",
            course="CS 101",
            due_date=date.today() + timedelta(days=1),
            description="Attend office hours",
            importance="Medium"
        )
        recommendations = generate_recommendations(task)
        assert 2 <= len(recommendations) <= 3

    def test_recommendations_are_distinct(self) -> None:
        """Test that all recommendations are unique (no duplicates)."""
        task = Task(
            id=1,
            name="Final Project",
            course="CS 101",
            due_date=date.today() + timedelta(days=7),
            description="Build project",
            importance="High"
        )
        recommendations = generate_recommendations(task)

        # Check for duplicates
        assert len(recommendations) == len(set(recommendations))

    def test_recommendations_not_empty(self) -> None:
        """Test that recommendations are not empty strings."""
        task = Task(
            id=1,
            name="Task",
            course="Course",
            due_date=date.today() + timedelta(days=1),
            description="Some task",
            importance="Medium"
        )
        recommendations = generate_recommendations(task)

        for rec in recommendations:
            assert rec.strip() != ""


class TestEncouragementGeneration:
    """Test encouragement message generation."""

    def test_encouragement_for_urgent_task(self) -> None:
        """Test enthusiastic encouragement for completing urgent task."""
        message = generate_encouragement(
            priority_category="Urgent",
            remaining_tasks=5
        )

        assert message is not None
        assert len(message) > 0
        # Check for enthusiastic tone
        assert any(word in message.lower() for word in ["excellent", "great", "outstanding", "amazing"])

    def test_encouragement_for_high_priority_task(self) -> None:
        """Test positive encouragement for completing high priority task."""
        message = generate_encouragement(
            priority_category="High",
            remaining_tasks=3
        )

        assert message is not None
        assert len(message) > 0
        assert any(word in message.lower() for word in ["great", "good", "well done", "nice"])

    def test_encouragement_for_medium_priority_task(self) -> None:
        """Test supportive encouragement for completing medium priority task."""
        message = generate_encouragement(
            priority_category="Medium",
            remaining_tasks=2
        )

        assert message is not None
        assert len(message) > 0

    def test_encouragement_for_low_priority_task(self) -> None:
        """Test acknowledgment for completing low priority task."""
        message = generate_encouragement(
            priority_category="Low",
            remaining_tasks=1
        )

        assert message is not None
        assert len(message) > 0

    def test_encouragement_mentions_remaining_tasks(self) -> None:
        """Test that encouragement mentions remaining task count."""
        message = generate_encouragement(
            priority_category="High",
            remaining_tasks=7
        )

        # Should mention the number 7 or "7" in the message
        assert "7" in message or "seven" in message.lower()

    def test_encouragement_for_last_task(self) -> None:
        """Test special encouragement when completing the last task."""
        message = generate_encouragement(
            priority_category="Medium",
            remaining_tasks=0
        )

        assert message is not None
        # Should celebrate completing all tasks
        assert any(word in message.lower() for word in ["all", "done", "finished", "complete"])

    def test_encouragement_keeps_short(self) -> None:
        """Test that encouragement messages are concise (<=4 sentences per spec)."""
        message = generate_encouragement(
            priority_category="High",
            remaining_tasks=5
        )

        # Count sentences (approximate by counting periods, exclamations, questions)
        sentence_count = message.count('.') + message.count('!') + message.count('?')
        assert sentence_count <= 4
