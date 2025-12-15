# Data Model: StudyFlow AI Companion

**Feature**: 001-studyflow-ai-companion | **Date**: 2025-12-14

## Overview

This document defines the core data entities for the StudyFlow AI Companion Phase I implementation. All entities are implemented as Python dataclasses with type annotations for clarity and validation.

## Core Entities

### Task

Represents an academic obligation (assignment, exam, project) managed by the student.

**Attributes**:

| Field | Type | Required | Validation | Description |
|-------|------|----------|------------|-------------|
| `id` | `int` | Yes | Auto-generated, unique, never reused | Auto-incrementing identifier starting at 1 |
| `name` | `str` | Yes | Non-empty after strip() | Task name (e.g., "CS 101 Final Project") |
| `course` | `str` | Yes | Non-empty after strip() | Course name (e.g., "Computer Science") |
| `due_date` | `datetime.date` | Yes | Must be today or future date | Deadline for task completion |
| `description` | `str` | Yes | Can be empty string | Detailed task description for complexity analysis |
| `importance` | `Literal["Low", "Medium", "High"]` | Yes | Must be one of ["Low", "Medium", "High"] | Student-stated importance level |
| `priority_score` | `float` | No | 0.0 <= score <= 100.0 | Calculated priority score (0-100) |
| `priority_category` | `Literal["Low", "Medium", "High", "Urgent"]` | No | Derived from priority_score | Priority category: Low (0-39), Medium (40-69), High (70-89), Urgent (90-100) |
| `completed` | `bool` | Yes | Defaults to False | Completion status |
| `created_at` | `datetime.datetime` | Yes | Auto-generated on creation | Timestamp when task was created |
| `updated_at` | `datetime.datetime` | Yes | Auto-updated on modification | Timestamp of last modification |

**Python Implementation**:
```python
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Literal

@dataclass
class Task:
    id: int
    name: str
    course: str
    due_date: date
    description: str
    importance: Literal["Low", "Medium", "High"]
    priority_score: float = 0.0
    priority_category: Literal["Low", "Medium", "High", "Urgent"] = "Low"
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Validate task data after initialization"""
        if not self.name.strip():
            raise ValueError("Task name cannot be empty")
        if not self.course.strip():
            raise ValueError("Course name cannot be empty")
        if self.due_date < date.today():
            raise ValueError(f"Due date must be in the future (today or later), got {self.due_date}")
        if self.importance not in ["Low", "Medium", "High"]:
            raise ValueError(f"Importance must be 'Low', 'Medium', or 'High', got '{self.importance}'")
        if not (0.0 <= self.priority_score <= 100.0):
            raise ValueError(f"Priority score must be between 0 and 100, got {self.priority_score}")
```

**State Transitions**:
- `completed: False → True` (when student marks task complete)
- `completed: True → False` (if student re-opens task - edge case support)
- `priority_score` and `priority_category` recalculated whenever task list is viewed (on-demand per clarification)
- `updated_at` timestamp updated on any field modification

**Relationships**:
- Tasks are stored in a flat list (no parent/child relationships in Phase I)
- No task dependencies (blocking relationships deferred to future phases)

**Uniqueness Rules**:
- `id` is unique and auto-incrementing (never reused even after deletion)
- `name` can duplicate (students may have multiple "Math Homework" tasks for different courses)

**Data Volume**:
- Typical: 5-20 active tasks per student
- Maximum tested: 100 tasks (stress test for priority calculation performance)

---

### Agent (Base Class)

Abstract base class defining the contract for all AI agents (Strategist, Timekeeper, etc.).

**Attributes**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `str` | Yes | Agent identifier (e.g., "Strategist", "Timekeeper") |
| `version` | `str` | Yes | Agent version for interface compatibility tracking (e.g., "1.0.0") |

**Methods**:

| Method | Input | Output | Description |
|--------|-------|--------|-------------|
| `process(input: AgentInput) -> AgentOutput` | AgentInput dataclass | AgentOutput dataclass | Abstract method - must be implemented by subclasses |

**Python Implementation**:
```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List

@dataclass
class AgentInput:
    """Standardized input for any agent"""
    tasks: List[Task]
    context: Dict[str, Any]  # Flexible metadata (current_date, user_preferences, etc.)

@dataclass
class AgentOutput:
    """Standardized output from any agent"""
    recommendations: List[str]
    metadata: Dict[str, Any]  # Scores, reasoning, confidence levels, etc.

class Agent(ABC):
    """Abstract base class for all AI agents"""

    def __init__(self, name: str, version: str):
        self.name = name
        self.version = version

    @abstractmethod
    def process(self, input: AgentInput) -> AgentOutput:
        """Process input and generate recommendations"""
        pass
```

---

### Strategist (Agent Subclass)

The Strategist agent analyzes tasks and provides prioritization guidance and recommendations.

**Attributes** (inherited from Agent):
- `name`: "Strategist"
- `version`: "1.0.0"

**Additional Attributes**:

| Field | Type | Description |
|-------|------|-------------|
| `interaction_history` | `List[str]` | Recent recommendations to avoid repetition |
| `workload_threshold` | `int` | Number of High/Urgent tasks that triggers workload warning (default: 3) |

**Methods**:

| Method | Input | Output | Description |
|--------|-------|--------|-------------|
| `process(input: AgentInput) -> AgentOutput` | AgentInput with tasks + context | AgentOutput with recommendations + metadata | Main processing method |
| `calculate_priority(task: Task) -> float` | Single Task | Priority score (0-100) | Weighted algorithm: due_date (50%), importance (35%), complexity (15%) |
| `categorize_priority(score: float) -> str` | Priority score | "Low", "Medium", "High", or "Urgent" | Maps score to category |
| `analyze_complexity(description: str) -> float` | Task description | Complexity score (0-15) | Keyword + length analysis |
| `generate_recommendations(task: Task) -> List[str]` | Single Task | List of 2-3 recommendations | Context-aware advice based on task type |
| `detect_workload_warning(tasks: List[Task]) -> Optional[str]` | List of tasks | Warning message or None | Checks if 3+ High/Urgent tasks exist |

**Python Implementation**:
```python
@dataclass
class Strategist(Agent):
    """AI agent for task prioritization and strategic recommendations"""

    interaction_history: List[str] = field(default_factory=list)
    workload_threshold: int = 3

    def __init__(self):
        super().__init__(name="Strategist", version="1.0.0")

    def process(self, input: AgentInput) -> AgentOutput:
        """
        Process tasks and generate prioritization recommendations

        Input context keys:
        - current_date: datetime.date (for due date proximity calculation)

        Output metadata keys:
        - task_priorities: Dict[int, float] (task ID → priority score mapping)
        - workload_warning: Optional[str] (warning message if heavy workload detected)
        - calculation_breakdown: Dict[int, Dict] (priority calculation factors per task)
        """
        # Implementation details in service layer
        pass

    def calculate_priority(self, task: Task, current_date: date) -> float:
        """
        Calculate weighted priority score (0-100)

        Formula: (due_date_score * 0.5) + (importance_score * 0.35) + (complexity_score * 0.15)
        """
        # Implementation details in priority_calculator.py service
        pass

    def categorize_priority(self, score: float) -> str:
        """Map priority score to category"""
        if score >= 90:
            return "Urgent"
        elif score >= 70:
            return "High"
        elif score >= 40:
            return "Medium"
        else:
            return "Low"

    def analyze_complexity(self, description: str) -> float:
        """
        Analyze task complexity based on description

        Returns 0-15 points:
        - 10-15: >200 chars OR keywords ["project", "research", "presentation"]
        - 5-9: 50-200 chars OR keywords ["assignment", "problem set"]
        - 0-4: <50 chars OR keywords ["reading", "review"]
        """
        # Implementation details in recommendation_engine.py service
        pass

    def generate_recommendations(self, task: Task) -> List[str]:
        """
        Generate 2-3 contextual recommendations based on task type

        Task type detection (case-insensitive keyword matching):
        - "exam" → study strategies
        - "project" → milestone planning
        - "assignment" → time blocking
        - "reading" → reading strategies
        - default → general time management
        """
        # Implementation details in recommendation_engine.py service
        pass

    def detect_workload_warning(self, tasks: List[Task]) -> Optional[str]:
        """
        Check if student has heavy workload (3+ High/Urgent tasks)

        Returns warning message if threshold exceeded, otherwise None
        """
        high_urgent_count = sum(1 for t in tasks if t.priority_score >= 70 and not t.completed)
        if high_urgent_count >= self.workload_threshold:
            return f"You have {high_urgent_count} urgent tasks. Consider: [workload management strategy]"
        return None
```

---

## Entity Relationships

```
[Student] (implicit - single user in Phase I)
    |
    | owns
    |
    v
[Task List] (in-memory List[Task])
    |
    | contains
    |
    v
[Task] (individual tasks)
    |
    | processed by
    |
    v
[Strategist Agent]
    |
    | generates
    |
    v
[AgentOutput] (recommendations + metadata)
```

**Notes**:
- No database relationships (foreign keys, joins) in Phase I - all data in-memory
- No user entity (single-user application assumes one student)
- No agent-to-agent relationships in Phase I (Strategist operates independently)

---

## Data Validation Rules

### Task Validation

1. **Name**: Non-empty after `strip()` (whitespace-only names rejected)
2. **Course**: Non-empty after `strip()`
3. **Due Date**: Must be `>= datetime.date.today()` (past dates rejected)
4. **Description**: No validation (empty string allowed)
5. **Importance**: Must be literal "Low", "Medium", or "High" (case-sensitive)
6. **Priority Score**: `0.0 <= score <= 100.0` (enforced after calculation)
7. **ID**: Auto-generated, never manually set by user

### Agent Input Validation

1. **tasks**: Must be `List[Task]` (type-checked at runtime)
2. **context**: Must include `current_date: datetime.date` for priority calculation

### Agent Output Validation

1. **recommendations**: Must be `List[str]` with 0-5 items (no empty recommendations)
2. **metadata**: Must include keys `task_priorities`, `workload_warning`, `calculation_breakdown`

---

## Data Lifecycle

### Task Lifecycle

1. **Creation**:
   - User provides: name, course, due_date, description, importance
   - System generates: id (auto-increment), created_at (datetime.now()), updated_at (datetime.now())
   - System calculates: priority_score, priority_category
   - System initializes: completed (False)

2. **Update**:
   - User modifies any field (name, course, due_date, description, importance)
   - System updates: updated_at (datetime.now())
   - System recalculates: priority_score, priority_category

3. **View**:
   - User requests task list display
   - System recalculates: priority_score, priority_category for all tasks (on-demand per clarification)
   - System sorts tasks by priority_score (descending)

4. **Completion**:
   - User marks task complete
   - System updates: completed (True), updated_at (datetime.now())
   - Task remains in list but excluded from priority warnings

5. **Deletion**:
   - User confirms deletion
   - System removes task from list
   - ID is never reused (gaps in ID sequence preserved)

### Agent Processing Lifecycle

1. **Input Assembly**:
   - System gathers all tasks from in-memory list
   - System provides context (current_date)

2. **Processing**:
   - Agent calculates priority scores for all tasks
   - Agent categorizes each task
   - Agent generates recommendations per task
   - Agent checks for workload warnings

3. **Output Delivery**:
   - Agent returns recommendations + metadata
   - System displays formatted output to user

---

## Storage Schema (Phase I: In-Memory)

**Data Structures**:

```python
# Global state (in-memory)
tasks: List[Task] = []
next_task_id: int = 1
strategist: Strategist = Strategist()

# ID lookup index (optional optimization)
task_index: Dict[int, Task] = {}  # Maps task ID → Task object for O(1) lookup
```

**Operations**:

| Operation | Complexity | Implementation |
|-----------|-----------|----------------|
| Add task | O(1) | `tasks.append(new_task)` |
| Get task by ID | O(1) | `task_index[task_id]` (with index) or O(n) without |
| Update task | O(1) | Direct attribute assignment |
| Delete task | O(n) | `tasks.remove(task)` |
| List all tasks | O(n log n) | `sorted(tasks, key=lambda t: t.priority_score, reverse=True)` |
| Count high-priority | O(n) | `sum(1 for t in tasks if t.priority_score >= 70)` |

**Migration Path** (Phase II):
- Export tasks to JSON: `json.dump([asdict(t) for t in tasks], file)`
- Import from JSON: `tasks = [Task(**data) for data in json.load(file)]`
- Migrate to SQLite: Create `tasks` table with schema matching Task fields

---

## Summary

### Entities Defined
1. **Task**: Core data model for academic obligations
2. **Agent** (abstract): Base class for all AI agents
3. **AgentInput**: Standardized agent input contract
4. **AgentOutput**: Standardized agent output contract
5. **Strategist**: Priority analysis and recommendation agent

### Validation Rules
- All required fields enforced via dataclass `__post_init__`
- Type safety via Python typing annotations
- Business logic validation (due dates in future, importance levels valid)

### Next Steps
- Generate agent contracts (JSON schema for AgentInput/AgentOutput)
- Generate quickstart.md (setup and run instructions)
- Update agent context with data model definitions
