# Implementation Plan: StudyFlow AI Companion

**Branch**: `001-studyflow-ai-companion` | **Date**: 2025-12-14 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-studyflow-ai-companion/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build the foundational StudyFlow AI Companion featuring "The Strategist" agent that helps students manage academic workload through intelligent task prioritization and contextual recommendations. The system will use Python 3.13+ with a clean, modular architecture implementing deterministic rule-based AI logic. Task data is stored in-memory (Phase I) with a menu-driven console interface using standard library components. The priority calculation algorithm analyzes due date proximity (50% weight), importance level (35% weight), and task complexity (15% weight) to generate scores and personalized recommendations based on task type patterns.

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**: UV (package manager), colorama (optional, for color-coded console output), standard library (datetime, dataclasses, typing, json, logging)
**Storage**: In-memory data structures with JSON file persistence (tasks.json, auto-save) - no external database
**Testing**: pytest (unit, integration, contract, E2E tests following TDD workflow), pytest-cov (coverage measurement, target 80%+), mypy (type checking), ruff (linting)
**Target Platform**: Cross-platform console application (Windows 10+, macOS 11+, Linux Ubuntu 20.04+)
**Project Type**: Single project (console application with modular Python classes)
**Performance Goals**: Strategist recommendations <2 seconds (deterministic rule-based logic, no LLM), task operations <1 second, priority recalculation <500ms
**Constraints**: <200MB memory for typical workloads (5-20 tasks), <30 seconds for complete task entry flow, console-based UI only (Phase I)
**Scale/Scope**: Single-user local application, 5-20 active tasks typical, 6 AI agents planned (Phase I implements Strategist agent only using rule-based recommendation engine)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Article 1: Agent-First Architecture ✅ COMPLIANT
- The Strategist agent is developed as an independent Python class with clearly defined inputs (task data) and outputs (recommendations, priority scores)
- Agent functionality exposed through well-defined methods that enable both autonomous operation and explicit invocation
- Agent code testable in isolation without requiring other agents (Phase I implements only Strategist)
- No inter-agent dependencies in Phase I; architecture supports message-passing for future agents

### Article 2: User Sovereignty ✅ COMPLIANT
- All AI recommendations are suggestions displayed to user; no automatic task modifications
- Menu-driven interface provides clear accept/modify/reject options for all operations
- User can disable AI feedback (graceful degradation when AI service unavailable per FR-015)
- No irreversible actions without confirmation (delete tasks require confirmation per FR-008)

### Article 3: Test-Driven Development ✅ COMPLIANT
- TDD workflow required: write failing tests → obtain approval → implement → refactor
- Test categories planned: unit tests (task model, priority calculation), integration tests (agent-to-UI flow), contract tests (agent interface), E2E tests (complete user workflows)
- Target: 80%+ code coverage for new code
- No code merge without passing tests (enforced by constitution)

### Article 5: Privacy and Data Protection ⚠️ PARTIAL COMPLIANCE
- **COMPLIANT**: Local-only storage (in-memory for Phase I, plain text files per clarification)
- **COMPLIANT**: No PII transmission to third-party APIs (rule-based AI, no LLM integration in Phase I)
- **DEFERRED**: Encryption at rest not implemented in Phase I (plain text files per clarification, acceptable for local single-user app)
- **JUSTIFICATION**: Phase I uses plain text local files with OS file permissions for protection (clarified requirement). Encryption deferred to Phase II when data persistence becomes file-based or Phase IV when cloud sync is introduced.

### Article 6: Performance and Responsiveness ✅ COMPLIANT
- Agent recommendations <2 seconds (constitution requirement met)
- Console UI remains responsive (no blocking operations during priority calculation)
- Graceful degradation when AI unavailable (FR-015)
- Priority recalculation on-demand (per clarification) optimizes performance

### Article 7: Simplicity and Incremental Complexity ✅ COMPLIANT
- YAGNI principle: Only implementing Strategist agent (Phase I), no speculative multi-agent framework
- Simple Python classes with dataclasses, no complex design patterns
- Standard library only (datetime, dataclasses, typing), minimal dependencies (colorama optional)
- In-memory storage (simplest approach for Phase I), no premature database introduction

### Article 8: Observability and Debugging ✅ COMPLIANT
- **IMPLEMENTED**: Python built-in logging module with DEBUG/INFO/WARN/ERROR levels, console output only in Phase I
- **COVERAGE**: Agent reasoning (Strategist), priority calculations, file I/O operations, error conditions
- **PHASE I SCOPE**: Console logging only (visible during development). File logging, log rotation, and structured JSON logs deferred to Phase II (production deployment).
- **JUSTIFICATION**: Minimal logging implementation using standard library satisfies Article 8 requirement without adding complexity or dependencies

### Article 32: Approved Technology Stack ⚠️ DEVIATION JUSTIFIED
- **APPROVED**: Python 3.11+ (using 3.13+ per user specification)
- **APPROVED**: pytest for testing
- **DEVIATION**: Constitution specifies SQLite for Phase 1-3, but implementation uses in-memory storage for Phase I
- **JUSTIFICATION**: In-memory storage is simpler than SQLite for console prototype, aligns with Article 7 (Simplicity). SQLite will be introduced in Phase II when data persistence across sessions becomes critical for desktop GUI. User specification explicitly states "no external database required for Phase I."

### Constitution Violations Requiring Justification

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| JSON file storage vs. SQLite (Article 32) | Phase I is rapid prototype for validating agent logic and UX patterns. In-memory storage eliminates database setup complexity and file I/O overhead. | SQLite adds unnecessary complexity for single-session console prototype. File-based persistence can be added incrementally when migrating to Phase II desktop app. Constitution prioritizes simplicity (Article 7) over strict tech stack adherence for early phases. |
| Minimal logging implementation (Article 8) | Phase I console app uses print statements for immediate debugging feedback. Formal logging framework adds overhead without value in local development. | Structured logging (DEBUG/INFO/WARN/ERROR levels) will be implemented in Phase II when application transitions to desktop GUI and logs become non-interactive. |
| Plain text storage vs. encryption (Article 5) | Clarification session established plain text with OS permissions is acceptable for Phase I local single-user app. Encryption complexity deferred to cloud sync phase. | Local file encryption adds significant implementation complexity (key management, decryption overhead) without material security benefit for personal devices. Students use app on devices they control (per assumptions). |

## Project Structure

### Documentation (this feature)

```text
specs/001-studyflow-ai-companion/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (technology validation, best practices)
├── data-model.md        # Phase 1 output (Task and Agent entity definitions)
├── quickstart.md        # Phase 1 output (setup and run instructions)
├── contracts/           # Phase 1 output (agent interface contracts)
│   └── strategist.json  # Strategist agent input/output contract
├── spec.md              # Feature specification (already created)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
src/
├── models/
│   ├── __init__.py
│   ├── task.py              # Task dataclass (name, course, due_date, description, importance, etc.)
│   └── agent.py             # Base Agent class and Strategist implementation
├── services/
│   ├── __init__.py
│   ├── file_storage.py          # JSON file persistence (save/load tasks.json, handle errors)
│   ├── priority_calculator.py   # Priority scoring algorithm (due date, importance, complexity)
│   ├── task_manager.py          # Task CRUD operations (add, update, delete, complete, list)
│   └── recommendation_engine.py # Rule-based recommendation logic (task type patterns)
├── cli/
│   ├── __init__.py
│   ├── menu.py              # Menu-driven interface (numbered choices)
│   ├── input_handler.py     # User input parsing and validation
│   └── output_formatter.py  # Console output formatting (colorama integration)
└── main.py                  # Application entry point and main loop

tests/
├── unit/
│   ├── test_task_model.py
│   ├── test_file_storage.py         # File persistence tests
│   ├── test_priority_calculator.py
│   ├── test_task_manager.py
│   └── test_recommendation_engine.py
├── integration/
│   ├── test_agent_workflows.py     # End-to-end agent interaction flows
│   └── test_cli_integration.py     # CLI + agent integration
└── contract/
    └── test_strategist_contract.py # Strategist agent input/output validation

pyproject.toml              # UV package configuration
README.md                   # Project overview and setup instructions
```

**Structure Decision**: Single project structure selected because:
1. Phase I is a console application with no frontend/backend separation
2. All components (models, services, CLI) are tightly integrated in one Python package
3. No mobile or web components in Phase I
4. Simplicity aligns with Article 7 (avoid premature architectural complexity)
5. Future phases can extract agents into separate packages if needed (modular design preserves optionality)

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| JSON file storage vs. SQLite (Article 32) | Phase I is rapid prototype for validating agent logic and UX patterns. In-memory storage eliminates database setup complexity and file I/O overhead. | SQLite adds unnecessary complexity for single-session console prototype. File-based persistence can be added incrementally when migrating to Phase II desktop app. Constitution prioritizes simplicity (Article 7) over strict tech stack adherence for early phases. |
| Minimal logging implementation (Article 8) | Phase I console app uses print statements for immediate debugging feedback. Formal logging framework adds overhead without value in local development. | Structured logging (DEBUG/INFO/WARN/ERROR levels) will be implemented in Phase II when application transitions to desktop GUI and logs become non-interactive. |
| Plain text storage vs. encryption (Article 5) | Clarification session established plain text with OS permissions is acceptable for Phase I local single-user app. Encryption complexity deferred to cloud sync phase. | Local file encryption adds significant implementation complexity (key management, decryption overhead) without material security benefit for personal devices. Students use app on devices they control (per assumptions). |
