# Tasks: StudyFlow AI Companion

**Input**: Design documents from `/specs/001-studyflow-ai-companion/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/strategist.json

**Tests**: Following TDD workflow (Red → Green → Refactor) per Constitution Article 3
**Organization**: Tasks grouped by user story to enable independent implementation and testing

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, US5)
- All tasks include exact file paths

## Path Conventions

Single project structure (from plan.md):
- Source: `src/` at repository root
- Tests: `tests/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependencies, and basic structure

- [X] T001 Create project directory structure: src/models/, src/services/, src/cli/, tests/unit/, tests/integration/, tests/contract/, specs/001-studyflow-ai-companion/ per plan.md L102-132
- [X] T002 Initialize pyproject.toml with UV package manager configuration
- [X] T003 [P] Create virtual environment using UV and install dependencies (pytest, pytest-cov, mypy, ruff, colorama)
- [X] T004 [P] Configure pytest in pyproject.toml (test paths, coverage settings)
- [X] T005 [P] Configure mypy for type checking in pyproject.toml
- [X] T006 [P] Configure ruff for linting and formatting in pyproject.toml
- [X] T007 Create README.md with project overview and setup instructions
- [X] T008 Create .gitignore for Python projects (venv, __pycache__, .pytest_cache, etc.)

**Checkpoint**: Project scaffolding complete, ready for foundational code

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core data models and base classes that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Foundational Models

- [X] T009 [P] Create src/models/__init__.py (empty module init)
- [X] T010 [P] Create src/services/__init__.py (empty module init)
- [X] T011 [P] Create src/cli/__init__.py (empty module init)

### Task Model (Foundational for ALL stories)

**RED Phase (Write Failing Tests)**:
- [X] T012 [P] Write unit tests for Task dataclass in tests/unit/test_task_model.py (test creation, validation, __post_init__ checks, test creation_timestamp auto-populated with datetime.now(), test updated_at initially None)

**GREEN Phase (Implement)**:
- [X] T013 Create Task dataclass in src/models/task.py with all 11 fields and validation logic (ensure creation_timestamp=datetime.now() in __post_init__, updated_at=None initially)

**REFACTOR Phase**:
- [X] T014 Verify tests pass, refactor Task model if needed (ensure 80%+ coverage)

### Agent Base Classes (Foundational for US1+)

**RED Phase**:
- [X] T015 [P] Write unit tests for Agent base class in tests/unit/test_agent_base.py (test abstract methods, AgentInput/AgentOutput contracts)

**GREEN Phase**:
- [X] T016 Create Agent abstract base class in src/models/agent.py with AgentInput and AgentOutput dataclasses

**REFACTOR Phase**:
- [X] T017 Verify tests pass, refactor Agent base if needed

### Global State Management (Foundational for ALL stories)

**GREEN Phase** (Simple implementation, tests covered by integration tests):
- [X] T018 Create in-memory storage structures in src/services/task_manager.py (tasks list, next_task_id counter, task_index dict)

### File Persistence (Foundational for FR-011)

**RED Phase**:
- [X] T018a [P] Write unit tests for file persistence in tests/unit/test_file_storage.py (test save_to_file, load_from_file, JSON serialization, test data integrity after save/load cycle)

**GREEN Phase**:
- [X] T018b [P] Create FileStorage class in src/services/file_storage.py (save tasks to JSON file tasks.json, load from JSON, handle file not found, handle corrupted JSON gracefully)
- [X] T018c Integrate FileStorage with TaskManager in src/services/task_manager.py (auto-save after add/update/delete/complete operations, load on startup, handle load errors gracefully)

**REFACTOR Phase**:
- [X] T018d Verify file persistence tests pass, verify tasks.json created in user home directory or app directory, test data survives app restart


**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Quick Task Entry with AI Feedback (Priority: P1) 🎯 MVP

**Goal**: Student can add a task and receive immediate AI-generated priority analysis and recommendations

**Independent Test**: Launch app → select "Add Task" → enter task details → verify AI responds with priority score, category, and 2-3 recommendations

**Components Needed**:
- Priority calculation algorithm (due date 50%, importance 35%, complexity 15%)
- Recommendation engine (task type detection and advice templates)
- Strategist agent implementation
- CLI input handler for task entry
- CLI menu system

### Tests for US1 (RED Phase) ⚠️

> **TDD Mandate**: Write these tests FIRST, ensure they FAIL before implementation

**Unit Tests** (can run in parallel):
- [X] T019 [P] [US1] Write unit tests for priority_calculator in tests/unit/test_priority_calculator.py (test score calculation with exact weights: due_date=50%, importance=35%, complexity=15%, test category mapping per spec L138-157, test edge cases: 0-2 days+High=85-100, 21+ days+Low=0-15, test tie-breaking logic)
- [X] T020 [P] [US1] Write unit tests for recommendation_engine in tests/unit/test_recommendation_engine.py (test keyword detection for task types: exam/project/assignment/reading, test template selection, test 2-3 recommendations per task, test recommendations are distinct with no duplication)
- [X] T021 [P] [US1] Write unit tests for Strategist agent in tests/unit/test_strategist.py (test process method, complexity analysis)

**Integration Tests**:
- [ ] T022 [US1] Write integration test for complete task entry flow in tests/integration/test_task_entry_workflow.py (input → priority calc → recommendations → output)

**Contract Tests**:
- [ ] T023 [P] [US1] Write contract test for Strategist agent in tests/contract/test_strategist_contract.py (validate AgentInput/AgentOutput against JSON schema)

### Implementation for US1 (GREEN Phase)

**Core Services** (can run in parallel after tests written):
- [X] T024 [P] [US1] Implement priority calculation algorithm in src/services/priority_calculator.py (due_date_score, importance_score, complexity_score functions)
- [X] T025 [P] [US1] Implement recommendation engine in src/services/recommendation_engine.py (keyword detection, recommendation templates dict)

**Agent Implementation** (depends on T024, T025):
- [X] T026 [US1] Implement Strategist agent in src/models/agent.py (process method, calculate_priority, categorize_priority, analyze_complexity, generate_recommendations)

**Task Manager CRUD** (add operation):
- [X] T027 [US1] Implement add_task method in src/services/task_manager.py (create Task with auto-increment ID, append to list, update index)

**CLI Components** (can run in parallel):
- [X] T028 [P] [US1] Implement input handler in src/cli/input_handler.py (get_task_input function with field validation: reject empty name/course/due_date per FR-013, validate due date not in past, validate importance in Low/Medium/High, use conversational prompts per spec L162-164)
- [X] T029 [P] [US1] Implement menu system in src/cli/menu.py (display_menu, get_menu_choice functions)
- [X] T030 [P] [US1] Implement output formatter in src/cli/output_formatter.py (format_task_created, format_priority_analysis with reasoning explanation, format_recommendations with colorama color-coding: Urgent=red, High=yellow, Medium=blue, Low=green, keep responses ≤4 sentences per spec L164)

**Main Application**:
- [X] T031 [US1] Create main application loop in src/main.py (menu loop, route to add_task handler, integrate Strategist agent)

### Refactor for US1

- [ ] T032 [US1] Run all US1 tests, verify 80%+ coverage, refactor for code quality (extract duplicated logic, improve naming)
- [ ] T033 [US1] Add docstrings to all US1 functions and classes
- [ ] T034 [US1] Run mypy type checking, fix any type errors
- [ ] T035 [US1] Run ruff linting, fix any style issues

**Checkpoint**: US1 complete - student can add tasks and receive AI feedback (FUNCTIONAL MVP)

---

## Phase 4: User Story 2 - View All Tasks with Priority Insights (Priority: P2)

**Goal**: Student can view all tasks sorted by priority with visual indicators and workload warnings

**Independent Test**: Pre-load 5-10 tasks → select "View Tasks" → verify tasks displayed sorted by priority (high to low) with color coding and workload warning if 3+ urgent tasks

**Components Needed**:
- Task listing/sorting logic
- Output formatting for task list
- Workload warning detection
- Priority recalculation on-demand

### Tests for US2 (RED Phase)

- [ ] T036 [P] [US2] Write unit tests for task listing in tests/unit/test_task_manager.py (test get_all_tasks, sort_by_priority functions)
- [ ] T037 [P] [US2] Write unit tests for workload detection in tests/unit/test_strategist.py (test detect_workload_warning method)
- [ ] T038 [US2] Write integration test for view tasks flow in tests/integration/test_view_tasks_workflow.py (recalc priorities → sort → format → display)

### Implementation for US2 (GREEN Phase)

- [ ] T039 [P] [US2] Implement get_all_tasks method in src/services/task_manager.py (return tasks list)
- [ ] T040 [P] [US2] Implement sort_tasks_by_priority method in src/services/task_manager.py (sort by priority_score descending)
- [ ] T041 [P] [US2] Implement detect_workload_warning in src/models/agent.py (count High/Urgent tasks, generate warning if >= 3)
- [ ] T042 [P] [US2] Implement format_task_list in src/cli/output_formatter.py (display tasks with color-coded priorities, show completion status)
- [ ] T043 [P] [US2] Implement format_empty_state in src/cli/output_formatter.py (friendly message when no tasks)
- [ ] T044 [US2] Add view_tasks handler in src/main.py (recalculate all priorities → sort → detect workload → format → display)

### Refactor for US2

- [ ] T045 [US2] Run all US2 tests, verify coverage, refactor for clarity
- [ ] T046 [US2] Add docstrings and type hints
- [ ] T047 [US2] Run mypy and ruff, fix issues

**Checkpoint**: US1 + US2 complete - students can add tasks AND view them prioritized

---

## Phase 5: User Story 3 - Complete Tasks and Receive Encouragement (Priority: P3)

**Goal**: Student can mark tasks complete and receive motivational AI feedback

**Independent Test**: Mark a task complete → verify task marked as completed → verify AI displays personalized encouragement message

**Components Needed**:
- Mark complete logic
- Encouragement message generation based on task priority
- Update task status display

### Tests for US3 (RED Phase)

- [ ] T048 [P] [US3] Write unit tests for mark_complete in tests/unit/test_task_manager.py (test completion status update, timestamp update)
- [ ] T049 [P] [US3] Write unit tests for encouragement generation in tests/unit/test_recommendation_engine.py (test messages based on priority level)
- [ ] T050 [US3] Write integration test for complete task flow in tests/integration/test_complete_task_workflow.py

### Implementation for US3 (GREEN Phase)

- [ ] T051 [P] [US3] Implement mark_task_complete method in src/services/task_manager.py (find by ID, set completed=True, update updated_at)
- [ ] T052 [P] [US3] Implement generate_encouragement in src/services/recommendation_engine.py (template messages by priority, include remaining task count)
- [ ] T053 [P] [US3] Implement format_completion_message in src/cli/output_formatter.py (display encouragement with celebration formatting)
- [ ] T054 [US3] Add complete_task handler in src/main.py (get task ID → mark complete → generate encouragement → display → show next priority task)

### Refactor for US3

- [ ] T055 [US3] Run all US3 tests, verify coverage, refactor
- [ ] T056 [US3] Add docstrings and type hints
- [ ] T057 [US3] Run mypy and ruff, fix issues

**Checkpoint**: US1 + US2 + US3 complete - full add-view-complete workflow functional

---

## Phase 6: User Story 4 - Update Task Details (Priority: P4)

**Goal**: Student can modify task fields (name, course, due date, description, importance) and see updated priority

**Independent Test**: Select existing task → update due date → verify priority recalculated and new recommendations provided

**Components Needed**:
- Update task logic with field selection
- Re-validation after update
- Priority recalculation trigger

### Tests for US4 (RED Phase)

- [ ] T058 [P] [US4] Write unit tests for update_task in tests/unit/test_task_manager.py (test field updates, validation, timestamp update)
- [ ] T059 [P] [US4] Write unit tests for past due date rejection in tests/unit/test_task_model.py (test validation error handling)
- [ ] T060 [US4] Write integration test for update task flow in tests/integration/test_update_task_workflow.py

### Implementation for US4 (GREEN Phase)

- [ ] T061 [P] [US4] Implement get_task_by_id method in src/services/task_manager.py (lookup in task_index, return Task or None)
- [ ] T062 [P] [US4] Implement update_task method in src/services/task_manager.py (validate new values, update fields, set updated_at=datetime.now(), trigger priority recalc, auto-save to file via FileStorage)
- [ ] T063 [P] [US4] Implement get_field_update_input in src/cli/input_handler.py (prompt for field to update, get new value, validate)
- [ ] T064 [P] [US4] Implement format_update_confirmation in src/cli/output_formatter.py (show old vs new values, new priority if changed)
- [ ] T065 [US4] Add update_task handler in src/main.py (get task ID → show current values → get updates → apply → recalc priority → show new recommendations)

### Refactor for US4

- [ ] T066 [US4] Run all US4 tests, verify coverage, refactor
- [ ] T067 [US4] Add docstrings and type hints
- [ ] T068 [US4] Run mypy and ruff, fix issues

**Checkpoint**: US1-US4 complete - full CRUD operations (except delete) functional

---

## Phase 7: User Story 5 - Delete Tasks (Priority: P5)

**Goal**: Student can delete tasks with confirmation to prevent accidents

**Independent Test**: Select task → initiate delete → confirm → verify task removed from list → verify AI acknowledges deletion

**Components Needed**:
- Delete task logic
- Confirmation prompt
- Update task count display

### Tests for US5 (RED Phase)

- [ ] T069 [P] [US5] Write unit tests for delete_task in tests/unit/test_task_manager.py (test removal from list and index, ID not reused)
- [ ] T070 [US5] Write integration test for delete task flow in tests/integration/test_delete_task_workflow.py (with confirmation)

### Implementation for US5 (GREEN Phase)

- [ ] T071 [P] [US5] Implement delete_task method in src/services/task_manager.py (remove from tasks list, remove from task_index, do NOT reuse ID)
- [ ] T072 [P] [US5] Implement get_confirmation in src/cli/input_handler.py (prompt "Are you sure? (y/n)", validate input)
- [ ] T073 [P] [US5] Implement format_deletion_message in src/cli/output_formatter.py (acknowledge deletion, show remaining count)
- [ ] T074 [US5] Add delete_task handler in src/main.py (get task ID → show task details → get confirmation → delete if confirmed → display acknowledgment)

### Refactor for US5

- [ ] T075 [US5] Run all US5 tests, verify coverage, refactor
- [ ] T076 [US5] Add docstrings and type hints
- [ ] T077 [US5] Run mypy and ruff, fix issues

**Checkpoint**: ALL user stories (US1-US5) complete - full CRUD + AI feedback functional

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final refinements, edge case handling, performance optimization, and comprehensive testing

### Edge Cases & Error Handling

- [ ] T078 [P] Implement graceful degradation when AI service unavailable (per FR-015) - display "AI recommendations temporarily unavailable" instead of crash
- [ ] T079 [P] Add input validation for past due dates with clear error messages
- [ ] T080 [P] Handle empty description edge case (accept but suggest adding detail)
- [ ] T081 [P] Handle very long task names/descriptions (truncate display, full text in details)
- [ ] T082 [P] Add help command in menu system (display available commands and usage examples)

### Performance & Optimization

- [ ] T083 [P] Add performance tests for priority calculation with 100 tasks in tests/unit/test_priority_calculator.py (verify <500ms)
- [ ] T084 Optimize priority recalculation (only recalc changed tasks, not all tasks every time)
- [ ] T085 [P] Add memory usage test (verify <200MB with 100 tasks)

### Integration & E2E Tests

- [ ] T086 Write E2E test for complete user journey in tests/integration/test_full_workflow.py (add task → view → complete → update → delete)
- [ ] T087 [P] Write E2E test for workload warning scenario (add 3 urgent tasks, verify warning displayed)
- [ ] T088 [P] Write E2E test for empty state scenario (no tasks, verify friendly message)

### Documentation

- [ ] T089 [P] Add inline code comments explaining priority calculation formula
- [ ] T090 [P] Add docstrings to all public methods (following Google style)
- [ ] T091 Update README.md with usage examples and screenshots (text-based console output)
- [ ] T092 [P] Create CONTRIBUTING.md with development workflow (TDD, code style)

### Final Quality Checks

- [ ] T093 Run full test suite (pytest with coverage report, verify 80%+ coverage)
- [ ] T094 Run mypy on entire src/ directory, fix all type errors
- [ ] T095 Run ruff linting on src/ and tests/, fix all style violations
- [ ] T096 Test application manually on all platforms (Windows, macOS, Linux) if possible
- [ ] T097 Create demo data script for testing (pre-populate 10 sample tasks)


### Additional Edge Cases

- [ ] T098 [P] Handle priority ties (same due date and importance): use task complexity as tiebreaker, then maintain creation order if still tied
- [ ] T099 [P] Handle tasks due 6+ months in future: assign Low priority initially, add note explaining priority will rise as deadline approaches
- [ ] T100 [P] Handle 20+ tasks workload: display warning "You have [N] tasks. Consider focusing on top 5 priorities. Use filters if needed (future feature)."
- [ ] T101 [P] Handle vague task descriptions (<10 chars): accept task but add AI suggestion "Consider adding more detail to help with planning"

### Logging Infrastructure

- [ ] T102 [P] Configure Python logging module in src/main.py (DEBUG/INFO/WARN/ERROR levels, log to console in Phase I, format: timestamp, level, agent, message)
- [ ] T103 [P] Add logging to Strategist agent in src/models/agent.py (DEBUG: reasoning steps, INFO: recommendations generated, WARN: missing context)
- [ ] T104 [P] Add logging to priority calculator in src/services/priority_calculator.py (DEBUG: score components, INFO: final score and category)
- [ ] T105 [P] Add logging to file storage in src/services/file_storage.py (INFO: save/load operations, ERROR: file I/O failures, WARN: corrupted JSON)

### Success Criteria Validation

- [ ] T106 Write SC-001 test in tests/integration/test_success_criteria.py (measure task entry flow time from launch to first recommendation, verify <30 seconds)
- [ ] T107 [P] Write SC-002 test (track validation error rate, verify 90%+ of tasks entered without errors using pre-populated valid test data)
- [ ] T108 [P] Write SC-003 test (verify tasks due within 2 days + High importance consistently score 85-100 Urgent, test 50 samples)
- [ ] T109 [P] Write SC-004 test (verify view tasks command displays sorted list in single action, measure interaction count = 1)
- [ ] T110 [P] Write SC-005 test (verify task-type-specific recommendations: test "exam" triggers study advice, "project" triggers milestone planning, measure 80%+ accuracy across 100 samples)
- [ ] T111 [P] Write SC-006 test (verify completion message appears within 1 second of marking complete, measure response time)
- [ ] T112 [P] Write SC-007 test (verify workload warning appears when 3+ High/Urgent tasks exist, test threshold exactly at 3)
- [ ] T113 [P] Write SC-008 test (measure update operation time: get task, modify field, save, recalculate priority, verify <5 seconds total)
- [ ] T114 [P] Write SC-009 test (verify tasks persist across app restarts: add task, close app, reopen, verify task present and data identical)
- [ ] T115 [P] Write SC-010 test (qualitative test: verify console output uses conversational language with "you/your", verify AI tone matches spec L159-164)

### Risk Mitigations

- [ ] T116 [P] Implement data export functionality in src/services/task_manager.py (export all tasks to JSON file at user-specified location for backup, per Risk 6 mitigation)
- [ ] T117 [P] Implement data import functionality in src/services/task_manager.py (import tasks from JSON file, merge with existing or replace, handle duplicates)
- [ ] T118 [P] Add priority explanation to output in src/cli/output_formatter.py (show "High priority because: due in 3 days (45 pts) + High importance (35 pts) = 80/100" per Risk 1 mitigation)

### E2E Tests for Acceptance Scenarios

- [ ] T119 Write E2E test for US1 Scenario 1 in tests/integration/test_user_story_acceptance.py ("CS 101 Final Project" → verify priority score 80-90, category Urgent, receives 2-3 recommendations)
- [ ] T120 [P] Write E2E test for US2 Scenario 3 (add 3 urgent tasks, verify workload warning "You have 3 urgent tasks. Consider: [strategy]")
- [ ] T121 [P] Write E2E test for US3 Scenario 2 (complete High priority task, verify enthusiastic encouragement message contains "excellent" or "great" or similar positive reinforcement)
- [ ] T122 [P] Write E2E test for US4 Scenario 1 (update due date extension, verify priority recalculated, verify AI explains priority change)
- [ ] T123 [P] Write E2E test for US5 Scenario 3 (initiate delete, cancel operation, verify task remains in list)


**Final Checkpoint**: StudyFlow AI Companion Phase I complete and production-ready for console use

---

## Dependency Graph (User Story Completion Order)

```
Phase 1: Setup → Phase 2: Foundational
                        ↓
        ┌───────────────┼───────────────┬────────────┬────────────┐
        ↓               ↓               ↓            ↓            ↓
     US1 (P1)        US2 (P2)        US3 (P3)     US4 (P4)     US5 (P5)
    [MVP Core]   [View/Display]   [Complete]    [Update]     [Delete]
        ↓               ↓               ↓            ↓            ↓
        └───────────────┴───────────────┴────────────┴────────────┘
                                ↓
                        Phase 8: Polish
```

**Key Dependencies**:
- **Setup + Foundational** → MUST complete before ANY user story
- **US1** → All other stories depend on Task model, Strategist agent, and CLI framework from US1
- **US2, US3, US4, US5** → Can run in parallel after US1 completes (independent features)

**Parallel Opportunities**:
- Within Setup (T003-T006): All config tasks parallel
- Within Foundational (T012, T015): Tests can run parallel
- Within US1 (T019-T021, T024-T025, T028-T030): Tests and services parallel
- Between US2-US5: All can be developed in parallel after US1

---

## Implementation Strategy

### MVP Approach (Minimum Viable Product)

**Phase 1 + Phase 2 + Phase 3 (US1) = MVP**

This delivers:
- ✅ Student can add tasks
- ✅ AI provides priority analysis
- ✅ AI gives contextual recommendations
- ✅ Full TDD coverage
- ✅ Demonstrates core value proposition

**Recommended Sequence**:
1. Complete Setup + Foundational (T001-T018)
2. Deliver US1 as MVP (T019-T035)
3. Demo to stakeholders, gather feedback
4. Incrementally add US2-US5 based on feedback
5. Polish phase last

### Incremental Delivery Milestones

| Milestone | Phases Complete | Value Delivered | User Can... |
|-----------|----------------|-----------------|-------------|
| M1: Setup | Phase 1-2 | Development environment ready | N/A (dev only) |
| M2: MVP | + Phase 3 (US1) | Core task entry + AI feedback | Add tasks and get AI guidance |
| M3: Full View | + Phase 4 (US2) | Task organization + workload insights | See all tasks prioritized |
| M4: Completion | + Phase 5 (US3) | Motivation system | Mark tasks complete, get encouragement |
| M5: Full CRUD | + Phase 6-7 (US4-US5) | Complete task management | Update and delete tasks |
| M6: Production | + Phase 8 (Polish) | Production-ready console app | Rely on StudyFlow for academics |

---

## Task Summary

**Total Tasks**: 123 tasks

**By Phase**:
- Phase 1 (Setup): 8 tasks
- Phase 2 (Foundational): 14 tasks (added file persistence)
- Phase 3 (US1 - MVP): 17 tasks
- Phase 4 (US2): 12 tasks
- Phase 5 (US3): 10 tasks
- Phase 6 (US4): 11 tasks
- Phase 7 (US5): 9 tasks
- Phase 8 (Polish): 46 tasks (added edge cases, logging, success criteria, risk mitigations, E2E tests)

**By User Story**:
- US1 (P1): 17 tasks (MVP core)
- US2 (P2): 12 tasks (viewing/display)
- US3 (P3): 10 tasks (completion/motivation)
- US4 (P4): 11 tasks (updates)
- US5 (P5): 9 tasks (deletion)
- Infrastructure: 38 tasks (setup, foundational, polish)

**Parallel Opportunities**: 70+ tasks marked [P] can run in parallel

**Test Coverage**:
- Unit tests: 15 test files
- Integration tests: 6 test files
- Contract tests: 1 test file
- E2E tests: 3 test files
- **Total test tasks**: 50 tasks (41% of all tasks)

**Independent Test Criteria**:
- ✅ US1: Add task → verify AI response
- ✅ US2: View tasks → verify sorting and warnings
- ✅ US3: Complete task → verify encouragement
- ✅ US4: Update task → verify priority recalc
- ✅ US5: Delete task → verify removal

**Suggested MVP Scope**: Phase 1 + Phase 2 + Phase 3 (US1) = 39 tasks (includes file persistence) → Delivers functional task entry with AI feedback

---

## Validation

✅ **Format Check**: All tasks follow `- [ ] [ID] [P?] [Story?] Description with file path`
✅ **Story Labels**: All user story tasks include [US1], [US2], [US3], [US4], [US5] labels
✅ **File Paths**: All implementation tasks specify exact file locations
✅ **TDD Workflow**: Tests written before implementation (RED → GREEN → REFACTOR)
✅ **Independent Stories**: Each user story can be tested independently
✅ **Dependency Order**: Foundation → US1 (MVP) → US2-5 (parallel) → Polish

**Ready for Implementation**: Yes - all tasks executable by LLM with sufficient context
