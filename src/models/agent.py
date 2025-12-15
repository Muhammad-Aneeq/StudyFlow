"""Agent base class and related dataclasses for AI agents."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from src.models.task import Task


@dataclass
class AgentInput:
    """
    Standardized input for any agent.

    Attributes:
        tasks: List of tasks to process
        context: Flexible metadata (current_date, user_preferences, etc.)
    """

    tasks: list[Task]
    context: dict[str, Any]


@dataclass
class AgentOutput:
    """
    Standardized output from any agent.

    Attributes:
        recommendations: List of strategic recommendations for the user
        metadata: Scores, reasoning, confidence levels, etc.
    """

    recommendations: list[str]
    metadata: dict[str, Any]


class Agent(ABC):
    """
    Abstract base class for all AI agents.

    All agents must implement the process() method to analyze tasks
    and generate recommendations.
    """

    def __init__(self, name: str, version: str) -> None:
        """
        Initialize an agent with a name and version.

        Args:
            name: Agent identifier (e.g., "Strategist", "Timekeeper")
            version: Agent version for interface compatibility tracking (e.g., "1.0.0")
        """
        self.name = name
        self.version = version

    @abstractmethod
    def process(self, input: AgentInput) -> AgentOutput:
        """
        Process input and generate recommendations.

        Args:
            input: AgentInput containing tasks and context

        Returns:
            AgentOutput containing recommendations and metadata
        """
        pass
