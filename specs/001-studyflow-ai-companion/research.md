# Research: StudyFlow AI Companion

**Feature**: 001-studyflow-ai-companion | **Date**: 2025-12-14

## Overview

This document captures research findings that informed technical decisions for the StudyFlow AI Companion implementation plan. All unknowns from the Technical Context have been resolved through best practices analysis and technology validation.

## Research Tasks Completed

### 1. Python 3.13+ for Console Application Development

**Decision**: Use Python 3.13+ as the core language

**Rationale**:
- Python 3.13 includes performance improvements (PEP 709 comprehension inlining, PEP 744 JIT compiler foundations) beneficial for priority calculation loops
- Mature standard library (datetime, dataclasses, typing) provides all necessary components without external dependencies
- UV package manager (selected by user) offers fast, reliable dependency resolution and virtual environment management
- Cross-platform console I/O works consistently across Windows, macOS, Linux without platform-specific code
- Strong typing support (typing module, dataclasses) enables early error detection and better IDE integration
- Excellent testing ecosystem (pytest) with fixture support ideal for TDD workflow

**Alternatives Considered**:
- **Node.js**: Rejected - JavaScript's async-first nature unnecessary for synchronous console app, weaker typing even with TypeScript
- **Rust**: Rejected - Compilation overhead and learning curve outweigh performance benefits for small-scale task management (5-20 tasks)
- **Go**: Rejected - Lacks dataclass-equivalent and requires more boilerplate for simple data structures

**Best Practices Applied**:
- Use dataclasses for Task and Agent models (concise, immutable-friendly, auto-generated `__repr__`)
- Type hints on all functions (enables mypy static analysis, improves documentation)
- F-strings for console output formatting (faster than `%` or `.format()`, more readable)
- Pathlib for file operations when persistence is added (platform-independent path handling)

### 2. UV Package Manager

**Decision**: Use UV for dependency management

**Rationale**:
- UV is significantly faster than pip (Rust-based resolver, parallel downloads)
- Lockfile support ensures reproducible builds across environments
- Integrated virtual environment management (`uv venv`, `uv pip`)
- Compatible with standard `pyproject.toml` format (no vendor lock-in)
- Actively maintained by Astral (same team as ruff, uv)

**Alternatives Considered**:
- **Poetry**: Rejected - Slower dependency resolution, heavier toolchain
- **pip + venv**: Rejected - No lockfile by default, slower resolution, manual venv management

**Best Practices Applied**:
- Define dependencies in `pyproject.toml` with version constraints (`colorama = "^0.4.6"`)
- Use `uv.lock` to lock exact versions for reproducibility
- Separate dev dependencies (`pytest`, `pytest-cov`) from production dependencies

### 3. In-Memory Storage for Phase I

**Decision**: Use Python lists and dictionaries for task storage (no database)

**Rationale**:
- Phase I is a single-session prototype for validating agent logic and UX patterns
- In-memory storage eliminates setup complexity (no schema migrations, connection management)
- Typical workload (5-20 tasks) fits comfortably in memory (<1MB data)
- Simplifies testing (no database fixtures or cleanup required)
- Aligns with Article 7 (Simplicity) - avoid premature optimization

**Alternatives Considered**:
- **SQLite**: Rejected for Phase I - Adds complexity (schema design, SQL queries, file I/O) without immediate value. Will be introduced in Phase II for persistent desktop app.
- **JSON files**: Rejected for Phase I - Requires file locking, error handling for corrupted files. Plain text file persistence deferred per constitution justification.
- **Pickle**: Rejected - Security risks (arbitrary code execution), not human-readable for debugging

**Best Practices Applied**:
- Use `List[Task]` for task collection (maintains insertion order, supports sorting)
- Use `Dict[int, Task]` for fast ID-based lookups (O(1) retrieval)
- Implement auto-incrementing ID counter (`next_id` variable) to ensure uniqueness
- Document migration path to SQLite in Phase II planning

### 4. Deterministic Rule-Based AI (No LLM Integration)

**Decision**: Implement priority calculation and recommendations using pure Python logic

**Rationale**:
- Deterministic algorithms are testable, predictable, and fast (<500ms calculation time)
- No external API dependencies (avoids network latency, API costs, rate limits)
- Graceful degradation unnecessary (rule-based logic always available)
- Full explainability (can show exact calculation factors: "85 points = 45 (due in 3 days) + 30 (high importance) + 10 (project complexity)")
- Aligns with Article 4 (Explainability) - users can inspect decision-making logic

**Alternatives Considered**:
- **OpenAI/Anthropic API**: Rejected for Phase I - Adds latency (2-5 seconds per request), cost ($$$), API key management complexity, non-deterministic output complicates testing
- **Local LLM (Ollama)**: Rejected - High memory footprint (4-8GB for 7B models), slow inference on consumer hardware, overkill for structured priority scoring
- **spaCy NLP**: Considered for task complexity analysis - Acceptable lightweight option if keyword matching proves insufficient

**Best Practices Applied**:
- **Priority Calculation**: Weighted formula (due_date_score * 0.5 + importance_score * 0.35 + complexity_score * 0.15)
- **Keyword Detection**: Use `str.lower()` and `in` operator for task type matching (`"exam" in description.lower()`)
- **Recommendation Templates**: Dict mapping task types to advice lists (`{"exam": ["Review lecture notes", "Create study guide"]}`)
- **Workload Analysis**: Count tasks with `priority_score >= 70` (High/Urgent threshold)

### 5. Menu-Driven Console Interface

**Decision**: Implement numbered menu choices (1. Add task, 2. View tasks, etc.)

**Rationale**:
- Clarification session confirmed menu-driven approach (user preference)
- Lower cognitive load than command syntax (no memorization required)
- Discoverable (all options visible on screen at once)
- Simple to implement (print menu → input() → match-case statement)
- Accessible to non-technical students (no command-line expertise required)

**Alternatives Considered**:
- **Command-based**: Rejected - Requires memorizing command syntax, higher error rate for new users
- **Natural language**: Rejected - Parsing complexity, ambiguity handling, slower input (typing full sentences)

**Best Practices Applied**:
- Display menu after every action (immediate feedback loop)
- Use `input().strip()` to handle whitespace
- Validate input against allowed choices (1-6), re-prompt on invalid input
- Provide "0. Exit" option for graceful shutdown
- Show context before menu (e.g., "You have 5 tasks. 2 are urgent.")

### 6. Colorama for Console Output Formatting (Optional)

**Decision**: Use colorama library for color-coded priority levels

**Rationale**:
- Enhances readability (visual distinction between Urgent, High, Medium, Low priority)
- Cross-platform (Windows ANSI color support)
- Lightweight (<100KB)
- Optional dependency (app works without it, degrades to plain text)

**Alternatives Considered**:
- **Rich**: Rejected - Heavier library (2MB+), more complex API, overkill for simple color coding
- **termcolor**: Rejected - No Windows support without colorama
- **ANSI codes directly**: Rejected - Breaks on Windows without colorama shim

**Best Practices Applied**:
- Wrap colorama import in try/except (graceful degradation if not installed)
- Define color constants (`URGENT_COLOR = Fore.RED`, `HIGH_COLOR = Fore.YELLOW`)
- Use `Style.RESET_ALL` after colored text to avoid color bleed
- Provide `--no-color` flag for accessibility (screen readers, color-blind users)

### 7. Priority Calculation Algorithm Design

**Decision**: Use weighted formula with three factors

**Algorithm**:
```
priority_score = (due_date_score * 0.5) + (importance_score * 0.35) + (complexity_score * 0.15)

due_date_score (50% weight):
  - 0-2 days:    45-50 points
  - 3-5 days:    35-44 points
  - 6-10 days:   25-34 points
  - 11-20 days:  15-24 points
  - 21+ days:    0-14 points

importance_score (35% weight):
  - High:   30-35 points
  - Medium: 15-29 points
  - Low:    0-14 points

complexity_score (15% weight):
  - Description >200 chars OR keywords ["project", "research", "presentation"]: 10-15 points
  - Description 50-200 chars OR keywords ["assignment", "problem set"]: 5-9 points
  - Description <50 chars OR keywords ["reading", "review"]: 0-4 points
```

**Rationale**:
- Due date proximity is most critical (50% weight) - prevents last-minute cramming
- Importance level reflects student's own judgment (35% weight) - respects user sovereignty
- Complexity provides tiebreaker and catches underestimated tasks (15% weight)
- Ranges allow for granularity (0-2 days isn't always 50 points - task due in 1 hour vs. 1 day differs)

**Best Practices Applied**:
- Use `datetime.date.today()` for current date (consistent across test runs)
- Calculate days until due: `(task.due_date - today).days`
- Handle negative days (overdue tasks): `max(0, days_until_due)` to avoid negative scores
- Keyword matching case-insensitive: `description.lower()`
- Store calculation factors in agent state for explainability

### 8. Testing Strategy

**Decision**: pytest with TDD workflow (Red → Green → Refactor)

**Test Categories**:
1. **Unit Tests** (test individual functions in isolation):
   - `test_task_model.py`: Task creation, validation, attribute access
   - `test_priority_calculator.py`: Score calculation for various date/importance/complexity combinations
   - `test_task_manager.py`: CRUD operations (add, update, delete, complete, list, find by ID)
   - `test_recommendation_engine.py`: Recommendation logic for different task types

2. **Integration Tests** (test component interactions):
   - `test_agent_workflows.py`: Task creation → priority calculation → recommendation generation
   - `test_cli_integration.py`: Menu navigation → user input → agent response → console output

3. **Contract Tests** (validate agent interfaces):
   - `test_strategist_contract.py`: Agent input validation (task data structure), output validation (priority score, category, recommendations)

4. **E2E Tests** (simulate complete user flows):
   - User adds task → views task list (sorted by priority) → marks task complete → receives encouragement

**Best Practices Applied**:
- Use pytest fixtures for test data (`@pytest.fixture` for sample tasks)
- Parameterize tests for multiple scenarios (`@pytest.mark.parametrize`)
- Mock current date for deterministic priority calculations (`unittest.mock.patch`)
- Test edge cases (empty task list, duplicate names, invalid dates)
- Measure code coverage with pytest-cov (target: 80%+)

### 9. Data Validation and Error Handling

**Decision**: Use dataclass field validators and explicit error messages

**Rationale**:
- Dataclasses support `__post_init__` for custom validation logic
- Early validation prevents invalid state (fail fast principle)
- Explicit error messages improve UX ("Due date must be in the future" vs. generic ValueError)

**Best Practices Applied**:
- Validate task name not empty (`if not task_name.strip(): raise ValueError`)
- Validate due date in future (`if due_date <= datetime.date.today(): raise ValueError`)
- Validate importance level in allowed set (`if importance not in ["Low", "Medium", "High"]: raise ValueError`)
- Handle non-integer ID input in CLI (`try: int(choice) except ValueError: print("Invalid")`)
- Provide clear error messages ("Task ID 99 not found. Available IDs: 1, 2, 3")

### 10. Agent Interface Design for Future Extensibility

**Decision**: Define agent base class with standardized input/output contracts

**Interface Design**:
```python
@dataclass
class AgentInput:
    """Input data for any agent"""
    tasks: List[Task]
    context: Dict[str, Any]  # Flexible metadata (current_date, user_preferences)

@dataclass
class AgentOutput:
    """Output from any agent"""
    recommendations: List[str]
    metadata: Dict[str, Any]  # Scores, reasoning, confidence levels

class Agent(ABC):
    @abstractmethod
    def process(self, input: AgentInput) -> AgentOutput:
        """Process input and generate recommendations"""
        pass
```

**Rationale**:
- Standardized interface enables future agents (Timekeeper, Prioritizer) to integrate seamlessly
- Input/output dataclasses provide type safety and serialization support (for contract tests)
- Metadata dict allows flexibility without breaking interface (add new fields without signature changes)
- Abstract base class enforces contract compliance (subclasses must implement `process()`)

**Best Practices Applied**:
- Use ABC (Abstract Base Class) to define agent contract
- Document expected metadata keys in docstrings
- Version agent interface (add `version: str` field to AgentOutput for backward compatibility checks)
- Validate inputs in `process()` method (raise TypeError if tasks is not List[Task])

## Summary of Resolved Unknowns

| Unknown from Technical Context | Resolution | Source |
|-------------------------------|-----------|--------|
| Language choice rationale | Python 3.13+ for performance, typing, standard library richness | Best practices research |
| Package manager selection | UV for speed, lockfiles, pyproject.toml compatibility | Dependency management research |
| Storage approach justification | In-memory for Phase I simplicity, SQLite deferred to Phase II | Phase I scope analysis |
| AI implementation strategy | Deterministic rule-based logic (no LLM) for testability and explainability | AI alternatives research |
| Interface design pattern | Menu-driven numbered choices per clarification session | UX research + user input |
| Console formatting approach | Colorama for cross-platform color support | Console library research |
| Priority algorithm specifics | Weighted formula (50% due date, 35% importance, 15% complexity) | Spec requirements + best practices |
| Testing framework and strategy | pytest with TDD workflow (unit, integration, contract, E2E tests) | Testing best practices research |
| Data validation approach | Dataclass `__post_init__` validation with explicit error messages | Python dataclass patterns |
| Agent extensibility design | ABC base class with AgentInput/AgentOutput contracts | Multi-agent architecture research |

## Next Steps

All research complete. Proceed to Phase 1 (Design & Contracts):
1. Generate `data-model.md` (Task and Agent entity definitions)
2. Generate `contracts/strategist.json` (Strategist agent interface contract)
3. Generate `quickstart.md` (setup and run instructions)
4. Update agent context with new technology choices
