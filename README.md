# StudyFlow AI Companion

An AI-powered task management companion designed specifically for students to help manage academic workload through intelligent task prioritization and contextual recommendations.

## Features

- **Quick Task Entry**: Add tasks with name, course, due date, description, and importance level
- **AI-Powered Priority Analysis**: Automatically calculates priority scores based on due date proximity (50%), importance level (35%), and task complexity (15%)
- **Smart Recommendations**: Receive contextual advice based on task type (exams, projects, assignments, readings)
- **Workload Warnings**: Get alerted when you have 3+ high-priority or urgent tasks
- **Task Management**: View, update, complete, and delete tasks with full CRUD operations
- **Motivational Feedback**: Receive encouragement messages when completing tasks

## Requirements

- Python 3.13 or higher
- UV package manager

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd StudyFlow
```

2. Create a virtual environment and install dependencies:
```bash
uv venv
source .venv/Scripts/activate  # On Windows
# OR
source .venv/bin/activate      # On macOS/Linux

uv pip install -e ".[dev]"
```

## Usage

Run the application:
```bash
python -m src.main
```

You'll see a menu-driven interface with the following options:
1. Add Task
2. View Tasks
3. Complete Task
4. Update Task
5. Delete Task
0. Exit

Follow the on-screen prompts to manage your tasks.

## Development

### Running Tests

Run the full test suite:
```bash
pytest
```

Run tests with coverage report:
```bash
pytest --cov=src --cov-report=html
```

### Type Checking

Run mypy for static type analysis:
```bash
mypy src/
```

### Code Linting and Formatting

Run ruff for linting:
```bash
ruff check src/ tests/
```

Auto-fix linting issues:
```bash
ruff check --fix src/ tests/
```

Format code:
```bash
ruff format src/ tests/
```

## Project Structure

```
src/
├── models/          # Data models (Task, Agent, Strategist)
├── services/        # Business logic (priority calculation, recommendations, task management)
├── cli/             # Console interface (menu, input handling, output formatting)
└── main.py          # Application entry point

tests/
├── unit/            # Unit tests for individual components
├── integration/     # Integration tests for component interactions
└── contract/        # Contract tests for agent interfaces
```

## Architecture

The application follows a modular architecture with clear separation of concerns:

- **Models Layer**: Defines data structures (Task, Agent, AgentInput, AgentOutput)
- **Services Layer**: Implements business logic (priority calculation, recommendations, file storage)
- **CLI Layer**: Handles user interaction (menu display, input validation, output formatting)
- **Agent Layer**: AI agent implementations (Strategist for priority analysis)

## Phase I Scope

This is Phase I of the StudyFlow project, focusing on:
- Console-based interface
- In-memory task storage with JSON file persistence
- The Strategist agent for task prioritization
- Deterministic rule-based AI (no LLM integration)

Future phases will add:
- Phase II: Desktop GUI application
- Phase III: Mobile applications
- Phase IV: Cloud synchronization and collaboration

## License

[License information to be added]

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines and workflow.
