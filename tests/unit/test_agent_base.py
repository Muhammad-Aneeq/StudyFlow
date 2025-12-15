"""Unit tests for Agent base class and related dataclasses."""

from datetime import date, timedelta

import pytest

from src.models.agent import Agent, AgentInput, AgentOutput
from src.models.task import Task


class TestAgentInput:
    """Test AgentInput dataclass."""

    def test_agent_input_creation(self) -> None:
        """Test creating AgentInput with tasks and context."""
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="Test",
            importance="Medium"
        )

        agent_input = AgentInput(
            tasks=[task],
            context={"current_date": date.today()}
        )

        assert len(agent_input.tasks) == 1
        assert agent_input.tasks[0] == task
        assert agent_input.context["current_date"] == date.today()

    def test_agent_input_with_empty_tasks(self) -> None:
        """Test creating AgentInput with empty task list."""
        agent_input = AgentInput(
            tasks=[],
            context={"current_date": date.today()}
        )

        assert len(agent_input.tasks) == 0
        assert agent_input.context["current_date"] == date.today()

    def test_agent_input_with_multiple_tasks(self) -> None:
        """Test creating AgentInput with multiple tasks."""
        tasks = [
            Task(
                id=1,
                name="Task 1",
                course="Course 1",
                due_date=date.today() + timedelta(days=1),
                description="Description 1",
                importance="High"
            ),
            Task(
                id=2,
                name="Task 2",
                course="Course 2",
                due_date=date.today() + timedelta(days=2),
                description="Description 2",
                importance="Low"
            )
        ]

        agent_input = AgentInput(
            tasks=tasks,
            context={"current_date": date.today()}
        )

        assert len(agent_input.tasks) == 2
        assert agent_input.tasks[0].name == "Task 1"
        assert agent_input.tasks[1].name == "Task 2"


class TestAgentOutput:
    """Test AgentOutput dataclass."""

    def test_agent_output_creation(self) -> None:
        """Test creating AgentOutput with recommendations and metadata."""
        agent_output = AgentOutput(
            recommendations=["Recommendation 1", "Recommendation 2"],
            metadata={
                "task_priorities": {1: 85.5, 2: 62.0},
                "workload_warning": None
            }
        )

        assert len(agent_output.recommendations) == 2
        assert agent_output.recommendations[0] == "Recommendation 1"
        assert agent_output.metadata["task_priorities"][1] == 85.5
        assert agent_output.metadata["workload_warning"] is None

    def test_agent_output_with_empty_recommendations(self) -> None:
        """Test creating AgentOutput with empty recommendations."""
        agent_output = AgentOutput(
            recommendations=[],
            metadata={}
        )

        assert len(agent_output.recommendations) == 0
        assert len(agent_output.metadata) == 0


class TestAgentBaseClass:
    """Test Agent abstract base class."""

    def test_agent_is_abstract(self) -> None:
        """Test that Agent cannot be instantiated directly."""
        with pytest.raises(TypeError, match="Can't instantiate abstract class"):
            Agent(name="TestAgent", version="1.0.0")  # type: ignore

    def test_agent_subclass_must_implement_process(self) -> None:
        """Test that Agent subclass must implement process method."""

        class IncompleteAgent(Agent):
            """Agent subclass without process implementation."""
            pass

        with pytest.raises(TypeError, match="Can't instantiate abstract class"):
            IncompleteAgent(name="Incomplete", version="1.0.0")  # type: ignore

    def test_agent_subclass_can_be_instantiated_with_process(self) -> None:
        """Test that Agent subclass can be instantiated if process is implemented."""

        class CompleteAgent(Agent):
            """Agent subclass with process implementation."""

            def process(self, input: AgentInput) -> AgentOutput:
                """Mock process implementation."""
                return AgentOutput(
                    recommendations=["Test recommendation"],
                    metadata={}
                )

        agent = CompleteAgent(name="Complete", version="1.0.0")
        assert agent.name == "Complete"
        assert agent.version == "1.0.0"

    def test_agent_process_method_signature(self) -> None:
        """Test that Agent.process has correct method signature."""

        class TestAgent(Agent):
            """Test agent implementation."""

            def process(self, input: AgentInput) -> AgentOutput:
                """Process input and return output."""
                return AgentOutput(
                    recommendations=[f"Processed {len(input.tasks)} tasks"],
                    metadata={"task_count": len(input.tasks)}
                )

        agent = TestAgent(name="Test", version="1.0.0")
        task = Task(
            id=1,
            name="Test Task",
            course="Test Course",
            due_date=date.today() + timedelta(days=1),
            description="Test",
            importance="Medium"
        )

        agent_input = AgentInput(
            tasks=[task],
            context={"current_date": date.today()}
        )

        output = agent.process(agent_input)

        assert isinstance(output, AgentOutput)
        assert len(output.recommendations) == 1
        assert output.recommendations[0] == "Processed 1 tasks"
        assert output.metadata["task_count"] == 1

    def test_agent_has_name_and_version_attributes(self) -> None:
        """Test that Agent subclass has name and version attributes."""

        class TestAgent(Agent):
            """Test agent implementation."""

            def process(self, input: AgentInput) -> AgentOutput:
                """Mock process implementation."""
                return AgentOutput(recommendations=[], metadata={})

        agent = TestAgent(name="TestAgent", version="2.0.0")
        assert agent.name == "TestAgent"
        assert agent.version == "2.0.0"
