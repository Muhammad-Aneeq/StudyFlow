# Quickstart Guide: StudyFlow AI Companion

**Feature**: 001-studyflow-ai-companion | **Date**: 2025-12-14

## Prerequisites

- **Python**: 3.13 or higher ([Download](https://www.python.org/downloads/))
- **UV Package Manager**: Install via:
  ```bash
  # macOS/Linux
  curl -LsSf https://astral.sh/uv/install.sh | sh

  # Windows (PowerShell)
  powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
- **Git**: For cloning the repository ([Download](https://git-scm.com/downloads))

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd StudyFlow
```

### 2. Checkout the Feature Branch

```bash
git checkout 001-studyflow-ai-companion
```

### 3. Create Virtual Environment

```bash
uv venv
```

### 4. Activate Virtual Environment

**macOS/Linux**:
```bash
source .venv/bin/activate
```

**Windows (Command Prompt)**:
```cmd
.venv\Scripts\activate
```

**Windows (PowerShell)**:
```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
uv pip install -e .
```

**Optional**: Install color output support
```bash
uv pip install colorama
```

### 6. Install Development Dependencies (for testing)

```bash
uv pip install -e ".[dev]"
```

This installs:
- `pytest` (test runner)
- `pytest-cov` (code coverage)
- `mypy` (type checking)
- `ruff` (linting and formatting)

## Running the Application

### Quick Start

```bash
python src/main.py
```

### Expected Output

```
Welcome to StudyFlow - Your AI Study Companion!

=== Main Menu ===
1. Add Task
2. View All Tasks
3. Mark Task Complete
4. Update Task
5. Delete Task
6. Help
0. Exit

Choose an option (0-6):
```

## Basic Usage

### Adding a Task

1. Select option `1. Add Task`
2. Enter task details when prompted:
   ```
   Task name: CS 101 Final Project
   Course: Computer Science
   Due date (YYYY-MM-DD): 2025-12-20
   Description: Build a web application
   Importance (Low/Medium/High): High
   ```
3. The AI Strategist will immediately respond with:
   - Priority score (e.g., 85/100)
   - Priority category (Urgent)
   - 2-3 contextual recommendations

### Viewing Tasks

1. Select option `2. View All Tasks`
2. Tasks are displayed sorted by priority (highest first):
   ```
   === Your Tasks (sorted by priority) ===

   [URGENT] #1: CS 101 Final Project (Priority: 85/100)
   Course: Computer Science
   Due: 2025-12-20 (6 days away)
   Status: Incomplete
   Description: Build a web application

   AI Recommendations:
   - Focus on this task first (due in 6 days)
   - Break into smaller milestones
   - Start with project planning today
   ```

### Marking a Task Complete

1. Select option `3. Mark Task Complete`
2. Enter task ID (shown in task list, e.g., `#1`)
3. AI celebrates your progress:
   ```
   Great work finishing your CS 101 Final Project!
   You're building momentum. 2 tasks remaining.
   ```

### Updating a Task

1. Select option `4. Update Task`
2. Enter task ID
3. Choose field to update (name, course, due date, description, importance)
4. Enter new value
5. AI recalculates priority and provides updated recommendations

### Deleting a Task

1. Select option `5. Delete Task`
2. Enter task ID
3. Confirm deletion (y/n)
4. AI acknowledges: "Task removed. 4 tasks remaining."

## Running Tests

### Run All Tests

```bash
pytest
```

### Run with Coverage Report

```bash
pytest --cov=src --cov-report=html
```

View coverage report: Open `htmlcov/index.html` in browser

### Run Specific Test Category

```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Contract tests only
pytest tests/contract/
```

### Run Type Checking

```bash
mypy src/
```

### Run Linting

```bash
ruff check src/
```

### Auto-Format Code

```bash
ruff format src/
```

## Project Structure

```
StudyFlow/
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py              # Task dataclass
│   │   └── agent.py             # Agent base class + Strategist
│   ├── services/
│   │   ├── __init__.py
│   │   ├── priority_calculator.py  # Priority scoring algorithm
│   │   ├── task_manager.py         # Task CRUD operations
│   │   └── recommendation_engine.py # Recommendation logic
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── menu.py              # Menu-driven interface
│   │   ├── input_handler.py     # User input parsing
│   │   └── output_formatter.py  # Console output formatting
│   └── main.py                  # Application entry point
├── tests/
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   └── contract/                # Contract tests
├── specs/
│   └── 001-studyflow-ai-companion/
│       ├── spec.md              # Feature specification
│       ├── plan.md              # Implementation plan
│       ├── research.md          # Technology research
│       ├── data-model.md        # Data model documentation
│       ├── quickstart.md        # This file
│       └── contracts/
│           └── strategist.json  # Agent contract
├── pyproject.toml               # UV configuration + dependencies
└── README.md                    # Project overview
```

## Troubleshooting

### Python Version Issues

**Problem**: `python: command not found` or wrong version

**Solution**:
- Install Python 3.13+ from [python.org](https://www.python.org/downloads/)
- On macOS: `brew install python@3.13`
- On Linux: `sudo apt install python3.13` (Ubuntu/Debian)
- Verify: `python --version` or `python3 --version`

### UV Not Found

**Problem**: `uv: command not found`

**Solution**:
- Reinstall UV: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Add UV to PATH (usually automatic, check `~/.bashrc` or `~/.zshrc`)
- Restart terminal

### Virtual Environment Activation Issues

**Problem**: `activate: command not found` (Windows PowerShell)

**Solution**:
- Enable script execution: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Then retry: `.venv\Scripts\Activate.ps1`

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'src'`

**Solution**:
- Ensure virtual environment is activated (check for `(.venv)` in terminal prompt)
- Reinstall in editable mode: `uv pip install -e .`
- Verify installation: `uv pip list` should show `studyflow`

### Tests Failing

**Problem**: Tests fail with "No module named pytest"

**Solution**:
- Install dev dependencies: `uv pip install -e ".[dev]"`
- Verify pytest installed: `pytest --version`

### Colorama Not Working (Windows)

**Problem**: Colors not displaying on Windows

**Solution**:
- Install colorama: `uv pip install colorama`
- Use Windows Terminal (better ANSI support than Command Prompt)
- If still not working, app will fall back to plain text

## Configuration

### Optional: Customize Agent Behavior

Create `config.py` in `src/` (for future phases):

```python
# Strategist agent configuration
WORKLOAD_THRESHOLD = 3  # Number of High/Urgent tasks for warning
PRIORITY_WEIGHTS = {
    "due_date": 0.5,      # 50% weight
    "importance": 0.35,   # 35% weight
    "complexity": 0.15    # 15% weight
}
```

*(Note: Phase I uses hardcoded defaults; config file support planned for Phase II)*

## Development Workflow (TDD)

### 1. Write Failing Test (Red)

```bash
# Create test file
touch tests/unit/test_new_feature.py

# Write test
# (see test examples in existing test files)

# Run test (should fail)
pytest tests/unit/test_new_feature.py
```

### 2. Implement Feature (Green)

```bash
# Implement minimum code to pass test
# (in appropriate src/ module)

# Run test (should pass)
pytest tests/unit/test_new_feature.py
```

### 3. Refactor

```bash
# Improve code while keeping tests passing
# Run all tests to ensure no regressions
pytest

# Check coverage
pytest --cov=src
```

## Next Steps

1. **Try the app**: Add 3-5 sample tasks with varying due dates
2. **Observe AI recommendations**: See how priority scores change based on due dates and importance
3. **Test edge cases**: Try past due dates, empty descriptions, duplicate names
4. **Run tests**: Execute `pytest` to verify everything works
5. **Read the spec**: Review [spec.md](./spec.md) for detailed requirements

## Support

- **Documentation**: See [plan.md](./plan.md) for architecture details
- **Data Model**: See [data-model.md](./data-model.md) for entity definitions
- **Contracts**: See [contracts/strategist.json](./contracts/strategist.json) for agent interface
- **Issues**: Report bugs via GitHub Issues (when repository is set up)

## Phase II Preview

Phase II (Desktop GUI) will add:
- Persistent storage (SQLite database)
- Graphical user interface (Electron + React or native)
- Additional AI agents (Timekeeper, Prioritizer)
- Calendar visualization
- Export functionality (CSV, PDF)

Stay tuned!
