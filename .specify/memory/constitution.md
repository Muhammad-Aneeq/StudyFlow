<!--
SYNC IMPACT REPORT
===================
Version Change: (new constitution) → 1.0.0
Modified Principles: N/A (initial constitution)
Added Sections:
  - All 10 articles (Core Development Principles through Amendment Process)
  - Governance section
Removed Sections: N/A
Templates Requiring Updates:
  ✅ plan-template.md - Constitution Check section references this document
  ✅ spec-template.md - Requirements align with user-first principles
  ✅ tasks-template.md - Task structure aligns with testing and quality principles
Follow-up TODOs: None
-->

# StudyFlow Development Constitution

## Core Principles

### Article 1: Agent-First Architecture (NON-NEGOTIABLE)

**MUST**: Every agent (Strategist, Timekeeper, Prioritizer, Coach, Reminder, Educator) MUST be developed as an independent, self-contained module with clearly defined inputs, outputs, and responsibilities.

**MUST**: Agent modules MUST expose their functionality through well-defined interfaces (function calls, message protocols) that enable both autonomous operation and explicit invocation.

**MUST**: Agent code MUST be testable in isolation—without requiring other agents to be present or functional.

**MUST NOT**: Agents MUST NOT directly access another agent's internal state. All inter-agent communication MUST occur through designated message-passing protocols or shared data contracts.

**Rationale**: StudyFlow's value proposition centers on six collaborative AI agents. If agents are tightly coupled or cannot operate independently, the system becomes brittle, untestable, and impossible to evolve incrementally. Agent independence ensures we can develop, test, deploy, and debug each agent separately while maintaining system coherence.

### Article 2: User Sovereignty (NON-NEGOTIABLE)

**MUST**: Every autonomous agent action that affects user data, schedules, priorities, or academic plans MUST be presented as a recommendation that the user can accept, modify, or reject.

**MUST**: The system MUST provide an override mechanism for every agent-generated decision. Users MUST be able to:
  - Disable specific agents temporarily or permanently
  - Adjust agent behavior parameters (e.g., reminder frequency, priority thresholds)
  - Manually override agent recommendations without losing data

**MUST**: The system MUST maintain an audit log of all agent actions and user overrides, accessible to the user on demand.

**MUST NOT**: Agents MUST NOT take irreversible actions (deleting user data, missing deadlines, rejecting opportunities) without explicit user confirmation.

**MUST NOT**: The system MUST NOT employ dark patterns (hiding override options, making rejection difficult, guilt-tripping language, artificial urgency).

**Rationale**: Students are the ultimate authority over their academic journey. AI agents are advisors, not dictators. Violating user sovereignty destroys trust and creates ethical/legal liability.

### Article 3: Test-Driven Development (NON-NEGOTIABLE)

**MUST**: All new features MUST follow the Test-Driven Development (TDD) cycle:
  1. Write failing tests that define expected behavior
  2. Obtain user/reviewer approval of test scenarios
  3. Verify tests fail (Red)
  4. Implement minimum code to pass tests (Green)
  5. Refactor while keeping tests passing (Refactor)

**MUST**: The following test categories are REQUIRED before any feature is considered complete:
  - **Unit Tests**: Test individual functions, classes, or agent methods in isolation (target: 80%+ coverage)
  - **Integration Tests**: Test agent-to-agent communication and cross-module workflows
  - **Contract Tests**: Validate that APIs, agent interfaces, and data schemas conform to documented contracts
  - **End-to-End (E2E) Tests**: Simulate real user workflows (e.g., "Student adds assignment → Strategist plans study blocks → Timekeeper schedules → Reminder alerts")

**MUST**: Tests MUST cover:
  - Happy path scenarios (typical user flows)
  - Edge cases (empty inputs, boundary values, conflicting agent recommendations)
  - Error conditions (network failures, missing data, agent unavailability)
  - Regression scenarios (bugs that were previously fixed)

**MUST NOT**: Code MUST NOT be merged without passing tests. Skipping tests requires documented approval from project lead and a technical debt ticket.

**Rationale**: TDD ensures StudyFlow's complex multi-agent system remains stable as it grows. Without rigorous testing, agent interactions become unpredictable, regressions multiply, and user trust erodes.

### Article 4: Explainability and Transparency

**MUST**: Every agent recommendation MUST include a human-readable explanation of:
  - Why the recommendation was made (reasoning, data sources)
  - What data was considered (user history, deadlines, workload)
  - What alternatives were considered (if applicable)

**MUST**: The system MUST provide a "Show me why" feature that allows users to inspect:
  - Agent decision-making logic
  - Data inputs used for recommendations
  - Confidence scores (if probabilistic)

**SHOULD**: Explanations SHOULD be tailored to user expertise level (e.g., beginner students get simplified explanations, advanced users get detailed reasoning).

**MUST NOT**: Agents MUST NOT provide recommendations with opaque reasoning (e.g., "Trust me, this is best").

**Rationale**: AI explainability builds trust and helps users learn from agent recommendations. Opaque "black box" systems are pedagogically harmful and ethically questionable.

### Article 5: Privacy and Data Protection

**MUST**: User data MUST be stored locally by default (Phase 1-3) with cloud sync as an optional feature (Phase 4+).

**MUST**: The system MUST implement encryption for:
  - Data at rest (database encryption)
  - Data in transit (TLS for cloud sync)
  - Credentials and API keys (environment variables, key vaults)

**MUST**: Agents MUST NOT transmit personally identifiable information (PII) to third-party APIs without explicit user consent and documented necessity.

**MUST**: The system MUST provide data export functionality (JSON, CSV) and data deletion capabilities (GDPR-compliant).

**MUST NOT**: The system MUST NOT log sensitive information (passwords, API keys, private notes) in plaintext.

**MUST NOT**: Agents MUST NOT share user data across users (StudyFlow is single-user focused initially; multi-user features require separate privacy design).

**Rationale**: Students entrust StudyFlow with sensitive academic data (grades, deadlines, personal notes). Privacy violations destroy trust and create legal risk.

### Article 6: Performance and Responsiveness

**MUST**: Agent recommendations MUST be generated within **2 seconds** for typical workloads (50 assignments, 100 study blocks, 30-day planning horizon).

**MUST**: The user interface (Phase 2+) MUST remain responsive during agent processing:
  - Show loading indicators for operations >500ms
  - Provide cancel buttons for long-running operations
  - Use background processing for non-blocking operations

**MUST**: The system MUST gracefully degrade when agents are slow or unavailable:
  - Cache previous recommendations
  - Allow manual user input as fallback
  - Display clear error messages

**SHOULD**: Agents SHOULD optimize for fast incremental updates (e.g., re-planning one assignment shouldn't require re-processing the entire schedule).

**MUST NOT**: The system MUST NOT block user input while agents are processing (unless processing is user-initiated and blocking is expected, e.g., "Re-optimize my entire schedule").

**Rationale**: Students need immediate feedback. Slow, unresponsive AI assistants frustrate users and reduce adoption.

### Article 7: Simplicity and Incremental Complexity

**MUST**: Follow the YAGNI principle (You Aren't Gonna Need It)—only implement features that are explicitly required for the current phase.

**MUST**: Prefer simple, readable code over clever abstractions. Avoid premature optimization and over-engineering.

**SHOULD**: Refactor code when complexity grows organically (Extract functions, introduce patterns) rather than designing elaborate frameworks upfront.

**MUST NOT**: Introduce design patterns (Factory, Strategy, Observer) without clear justification—document why the pattern solves a specific problem that simpler code cannot.

**MUST NOT**: Add configuration options, feature flags, or customization settings speculatively—only introduce them when real users request flexibility.

**Rationale**: Early-stage projects suffer from over-engineering. StudyFlow's architecture should emerge from real requirements, not hypothetical future scenarios.

### Article 8: Observability and Debugging

**MUST**: The system MUST implement structured logging with the following levels:
  - **DEBUG**: Detailed agent reasoning, intermediate calculations
  - **INFO**: User actions, agent recommendations, system events
  - **WARN**: Recoverable errors, degraded functionality, unusual conditions
  - **ERROR**: Failures requiring attention, data loss, crashed agents

**MUST**: Logs MUST include contextual metadata:
  - Timestamp (ISO 8601)
  - User identifier (anonymized in production)
  - Agent name (Strategist, Timekeeper, etc.)
  - Action/event description

**MUST**: The system MUST expose agent state for debugging (e.g., "Why did Timekeeper schedule this block at 8am?"):
  - Agent inputs (data considered)
  - Agent outputs (recommendations)
  - Decision path (reasoning steps)

**SHOULD**: The system SHOULD include developer tools (Phase 1-2) for inspecting agent behavior without requiring code changes.

**MUST NOT**: Logs MUST NOT contain sensitive data (passwords, grades, private notes) unless explicitly needed and redacted in production.

**Rationale**: Debugging multi-agent systems is hard. Rich observability tools reduce troubleshooting time and improve developer productivity.

### Article 9: Accessibility and Inclusion

**MUST**: The user interface (Phase 2+) MUST comply with WCAG 2.1 Level AA standards:
  - Keyboard navigation for all features
  - Screen reader compatibility (ARIA labels, semantic HTML)
  - Sufficient color contrast (4.5:1 for text)
  - Resizable text (up to 200% without breaking layout)

**MUST**: Agent-generated messages MUST use clear, jargon-free language accessible to students with varying English proficiency.

**SHOULD**: The system SHOULD support localization (Phase 4+) for non-English-speaking students.

**MUST NOT**: The system MUST NOT rely solely on color to convey information (use icons, labels, patterns).

**MUST NOT**: Agent recommendations MUST NOT make assumptions about student abilities, learning styles, or cultural backgrounds without user input.

**Rationale**: StudyFlow should be usable by all students, including those with disabilities, non-native English speakers, and diverse learning needs.

### Article 10: Versioning and Breaking Changes

**MUST**: The system MUST use semantic versioning (MAJOR.MINOR.PATCH) for releases:
  - **MAJOR**: Breaking changes to agent interfaces, data schemas, or user workflows
  - **MINOR**: New features (new agents, agent capabilities) that are backward-compatible
  - **PATCH**: Bug fixes, performance improvements, non-breaking changes

**MUST**: Breaking changes MUST include:
  - Migration scripts or documented upgrade paths
  - Deprecation warnings (at least one minor version before removal)
  - Backward-compatibility shims when feasible

**MUST**: Agent interfaces (input/output contracts) MUST remain stable within a major version—changes require MAJOR version bump.

**MUST NOT**: Phase transitions (Phase 1 → Phase 2) MUST NOT break existing user data or workflows—provide migration utilities or clear upgrade instructions.

**Rationale**: Students depend on StudyFlow during critical academic periods. Unexpected breakage (lost data, broken features) is unacceptable.

## Code Contribution Standards

### Article 11: Code Review Requirements

**MUST**: All code changes MUST be submitted via pull requests (PRs) with the following:
  - Clear description of what changed and why
  - Links to related issues, specs, or design documents
  - Screenshots/demos for UI changes (Phase 2+)
  - Test results (all tests passing)

**MUST**: PRs MUST be reviewed by at least one other developer before merging.

**MUST**: Reviewers MUST verify:
  - Code follows StudyFlow coding standards (formatting, naming conventions)
  - Tests exist and cover new functionality
  - No hardcoded secrets, API keys, or credentials
  - Agent changes respect user sovereignty (Article 2)
  - Changes align with current phase requirements (no premature features)

**SHOULD**: Large changes (>500 lines) SHOULD be broken into smaller, reviewable PRs when possible.

**MUST NOT**: PRs with failing tests, unresolved merge conflicts, or missing documentation MUST NOT be merged.

### Article 12: Branch Naming and Commit Standards

**MUST**: Branch names MUST follow the pattern: `<type>/<short-description>`
  - **feature/**: New functionality (e.g., `feature/strategist-agent`)
  - **fix/**: Bug fixes (e.g., `fix/timekeeper-timezone-bug`)
  - **refactor/**: Code improvements without behavior changes
  - **docs/**: Documentation updates
  - **test/**: Test additions or fixes

**MUST**: Commit messages MUST follow the Conventional Commits format:
  ```
  <type>(<scope>): <description>

  [optional body]

  [optional footer]
  ```
  - **Types**: feat, fix, refactor, test, docs, chore
  - **Scope**: agent name (strategist, timekeeper), module (auth, db), or component (ui, api)
  - **Description**: Imperative mood, lowercase, <72 characters

**Examples**:
  - `feat(strategist): add workload balancing algorithm`
  - `fix(reminder): correct timezone handling for notifications`
  - `test(coach): add integration tests for feedback generation`

**MUST NOT**: Commit messages like "fix bug", "update code", "WIP" are NOT acceptable for merges.

### Article 13: Definition of Done

A feature is considered **DONE** when:

**MUST**:
  - [ ] Code implemented and passes all linting/formatting checks
  - [ ] Unit tests written and passing (80%+ coverage for new code)
  - [ ] Integration tests written and passing (for multi-agent features)
  - [ ] Contract tests written and passing (for agent interfaces)
  - [ ] E2E tests written and passing (for user-facing workflows)
  - [ ] Code reviewed and approved by at least one peer
  - [ ] Documentation updated (README, inline comments, API docs if applicable)
  - [ ] No merge conflicts with main branch
  - [ ] User sovereignty verified (all agent actions respect Article 2)
  - [ ] Privacy checks passed (no PII leaks, Article 5)
  - [ ] Performance benchmarks met (Article 6)

**SHOULD**:
  - [ ] Manual QA performed (install, run, test feature as end-user would)
  - [ ] Accessibility checks passed (Phase 2+, Article 9)

**MUST NOT**:
  - [ ] No hardcoded secrets, credentials, or API keys
  - [ ] No debug logging left in production code
  - [ ] No commented-out code (delete or document why it's kept)

## Decision-Making Framework

### Article 14: Architectural Decision Authority

**MUST**: Architectural decisions (agent design, data models, tech stack choices) MUST be documented in Architecture Decision Records (ADRs) following the format in `.specify/templates/adr-template.md`.

**MUST**: The following stakeholders MUST approve architectural decisions:
  - **Project Lead**: Final authority on scope, priorities, trade-offs
  - **Technical Lead**: Authority on implementation approach, tech stack, patterns
  - **Agent Designer**: Authority on agent behavior, autonomy boundaries, inter-agent protocols

**SHOULD**: Architectural decisions SHOULD consider:
  - Alignment with current phase goals
  - Impact on user experience and sovereignty
  - Long-term maintainability and extensibility
  - Testing and debugging complexity

**MUST NOT**: Developers MUST NOT introduce new frameworks, libraries, or design patterns without:
  - Documenting the problem being solved
  - Considering simpler alternatives
  - Obtaining approval from Technical Lead

### Article 15: Feature Prioritization Process

**MUST**: Features MUST be prioritized by:
  1. **Current Phase Requirements**: Features outside the current phase are deferred
  2. **User Value**: Features that directly improve student outcomes (better grades, reduced stress) rank higher
  3. **Risk Reduction**: Features that address critical unknowns (agent coordination, data persistence) rank higher
  4. **Dependencies**: Features that unblock other work are prioritized

**MUST**: Feature requests MUST include:
  - User story (who benefits, how, why)
  - Acceptance criteria (how to know it's done)
  - Phase alignment (which phase does this belong to?)

**SHOULD**: Phase gates (Article 16) SHOULD be used to defer low-priority features to future phases.

**MUST NOT**: Features MUST NOT be added mid-phase unless they are critical bug fixes or blockers.

### Article 16: Technical Debt Management

**MUST**: Technical debt is ACCEPTABLE when:
  - It accelerates learning in early phases (Phase 1-2)
  - It unblocks critical user testing or validation
  - It avoids premature optimization
  - It is explicitly documented with a repayment plan

**MUST**: Technical debt MUST be documented with:
  - **Debt Ticket**: Issue describing what was compromised and why
  - **Repayment Plan**: Which phase will address the debt
  - **Impact Assessment**: What breaks if debt is not repaid

**MUST**: The following are UNACCEPTABLE forms of debt (must be fixed immediately):
  - Security vulnerabilities (API key leaks, XSS, SQL injection)
  - Privacy violations (PII leaks, unencrypted storage)
  - Data loss bugs (user data deleted or corrupted)
  - User sovereignty violations (agent overrides user without consent)

**MUST**: Technical debt MUST be reviewed at each phase gate—unresolved debt may block phase progression.

**MUST NOT**: Debt MUST NOT accumulate beyond **20% of total codebase** (measured by flagged issues, code comments, or linter warnings).

### Article 17: Refactor vs. Rebuild

**MUST**: Refactor (improve existing code) when:
  - Core logic is sound but implementation is messy
  - Tests exist and pass
  - Changes are localized (one module, one agent)

**MUST**: Rebuild (rewrite from scratch) when:
  - Fundamental design flaws make incremental improvement impossible
  - No tests exist and behavior is unclear
  - Technical debt exceeds 50% of module code
  - Rebuilding is faster than refactoring

**MUST**: Rebuilding MUST include:
  - ADR documenting why rebuild was chosen
  - Migration plan for existing user data
  - Test coverage plan (rebuild is not an excuse to skip tests)

**MUST NOT**: Rebuild MUST NOT be chosen out of frustration or preference for "greenfield" work—it requires documented justification.

### Article 18: Breaking Change Protocol

**MUST**: Breaking changes (agent interface changes, data schema migrations, removed features) MUST follow this process:
  1. Document the change in an ADR
  2. Propose migration path (automated scripts, manual steps, or deprecation timeline)
  3. Obtain approval from Project Lead
  4. Bump MAJOR version number
  5. Provide backward-compatibility shim if feasible
  6. Update all documentation and user-facing messaging

**MUST**: Users MUST be notified of breaking changes via:
  - Release notes (clear "Breaking Changes" section)
  - In-app warnings (if applicable)
  - Migration guide (step-by-step upgrade instructions)

**MUST NOT**: Breaking changes MUST NOT be introduced without user notification and migration support.

## Phase Progression Rules

### Article 19: Phase Completion Criteria

**MUST**: Each phase MUST meet the following criteria before progression:

#### Phase 1: Console Prototype (MVP)
  - [ ] All six agents (Strategist, Timekeeper, Prioritizer, Coach, Reminder, Educator) functional in console
  - [ ] User can input assignments, deadlines, preferences via CLI
  - [ ] Agents produce recommendations displayed in terminal
  - [ ] Local data storage (JSON or SQLite) working
  - [ ] Unit and integration tests passing (80%+ coverage)
  - [ ] Usability tested with 3+ real students (feedback documented)

#### Phase 2: Desktop GUI
  - [ ] All Phase 1 features ported to GUI
  - [ ] User sovereignty verified (all overrides functional)
  - [ ] Accessibility compliance (WCAG 2.1 AA)
  - [ ] Performance benchmarks met (Article 6)
  - [ ] E2E tests for GUI workflows passing
  - [ ] Beta tested with 10+ students (feedback incorporated)

#### Phase 3: Mobile App
  - [ ] All Phase 2 features available on mobile (iOS and/or Android)
  - [ ] Mobile-specific features (push notifications, widgets) working
  - [ ] Cross-device sync functional (if implemented)
  - [ ] Mobile performance optimized (battery, network usage)
  - [ ] Beta tested with 20+ students across devices

#### Phase 4: Cloud Integration
  - [ ] Cloud sync working (data backup, multi-device access)
  - [ ] Privacy and security audited (encryption, auth, GDPR compliance)
  - [ ] Cloud performance optimized (latency, cost)
  - [ ] Terms of service and privacy policy published
  - [ ] Beta tested with 50+ students

#### Phase 5: Production Platform
  - [ ] All Phase 4 features production-ready
  - [ ] Monitoring and alerting deployed (uptime, errors, performance)
  - [ ] Customer support process defined
  - [ ] Pricing and monetization (if applicable) implemented
  - [ ] Public launch executed (marketing, onboarding)

**MUST NOT**: A phase MUST NOT be considered complete if critical bugs, security issues, or privacy violations remain unresolved.

### Article 20: What Cannot Be Skipped

**MUST**: The following MUST be completed in EVERY phase (no exceptions):
  - User sovereignty verification (Article 2)
  - Test coverage (Article 3)
  - Privacy and security review (Article 5)
  - Performance benchmarking (Article 6)
  - Documentation updates

**MUST**: The following MUST be completed before Phase 2 (cannot be deferred):
  - Agent interface contracts (stable APIs for agent communication)
  - Data schema design (how assignments, schedules, user preferences are stored)
  - User override mechanisms (how users reject/modify agent recommendations)

**MUST NOT**: Testing, documentation, or security reviews MUST NOT be skipped to "move faster"—technical debt in these areas is unacceptable.

### Article 21: Migration and Backward Compatibility

**MUST**: Phase transitions MUST include data migration utilities:
  - Automated migration scripts (e.g., Phase 1 JSON → Phase 2 SQLite)
  - Validation checks (verify migrated data matches original)
  - Rollback instructions (in case migration fails)

**MUST**: User data MUST be preserved across phases—no data loss tolerated.

**SHOULD**: Configuration settings SHOULD carry forward when possible (user preferences, agent tuning).

**MUST NOT**: Phase transitions MUST NOT require users to manually re-enter data or reconfigure settings unless absolutely unavoidable (document why if necessary).

### Article 22: Phase Gate Approval Process

**MUST**: Each phase gate requires approval from:
  - **Project Lead**: Confirms phase goals achieved, user needs met
  - **Technical Lead**: Confirms quality gates passed, architecture sound
  - **User Advocate** (if available): Confirms usability, accessibility, user sovereignty respected

**MUST**: Phase gate review MUST include:
  - Demo of completed features
  - Review of test results and coverage
  - Review of user feedback (beta testing, surveys)
  - Review of outstanding technical debt

**MUST**: Phase gate approval MUST be documented (meeting notes, decisions, action items).

**MUST NOT**: Phase progression MUST NOT occur without explicit approval—implicit "we think it's ready" is insufficient.

## Quality Gates

### Article 23: Pre-Merge Quality Checks

**MUST**: The following checks MUST pass before any PR is merged:

**Automated Checks**:
  - [ ] All unit tests passing
  - [ ] All integration tests passing
  - [ ] All contract tests passing
  - [ ] Code coverage ≥80% for new code
  - [ ] Linting and formatting checks passing (e.g., ESLint, Prettier, Black)
  - [ ] No high-severity security vulnerabilities (dependency scans)

**Manual Checks**:
  - [ ] Code review approved by at least one peer
  - [ ] User sovereignty verified (agent actions respect Article 2)
  - [ ] No hardcoded secrets or credentials
  - [ ] Documentation updated

**MUST**: CI/CD pipeline MUST enforce automated checks—no manual bypassing.

**MUST NOT**: PRs with failing checks MUST NOT be merged (no "fix it later").

### Article 24: Performance Thresholds

**MUST**: The system MUST meet the following performance thresholds:

**Response Times** (95th percentile):
  - Agent recommendations: <2 seconds
  - UI interactions (clicks, navigation): <200ms
  - Data save operations: <1 second
  - Cloud sync (Phase 4+): <5 seconds

**Resource Usage**:
  - Memory: <500MB for typical workloads (Phase 1-2)
  - Storage: <100MB per user (excluding large attachments)
  - Battery (mobile, Phase 3+): <5% drain per hour of active use

**MUST**: Performance benchmarks MUST be automated and run on every PR (regression detection).

**MUST**: Performance regressions >20% MUST block merges until resolved.

**MUST NOT**: "It works on my machine" is NOT sufficient—benchmarks MUST run on standardized test environments.

### Article 25: Security Requirements

**MUST**: The following security practices MUST be followed:

**Code Security**:
  - [ ] No hardcoded credentials, API keys, or secrets
  - [ ] Input validation for all user-provided data (prevent injection attacks)
  - [ ] Output sanitization for user-generated content (prevent XSS)
  - [ ] Dependency vulnerability scans (monthly, or on every PR)

**Data Security**:
  - [ ] Encryption at rest for local databases (Phase 2+)
  - [ ] Encryption in transit for cloud sync (TLS 1.3, Phase 4+)
  - [ ] Secure credential storage (OS keychains, env vars, NOT plaintext)

**Authentication & Authorization** (Phase 4+):
  - [ ] Secure password hashing (bcrypt, Argon2)
  - [ ] Rate limiting on login attempts
  - [ ] Session management (secure tokens, expiration)

**MUST**: Security audits MUST occur:
  - Before each phase gate
  - After any major refactor of auth or data handling
  - At least quarterly in production (Phase 5+)

**MUST NOT**: Known security vulnerabilities MUST NOT remain unpatched for >7 days.

### Article 26: Accessibility Compliance

**MUST** (Phase 2+): The UI MUST comply with WCAG 2.1 Level AA:
  - [ ] Keyboard navigation for all interactive elements
  - [ ] Screen reader compatibility (tested with NVDA, JAWS, or VoiceOver)
  - [ ] Color contrast ratios ≥4.5:1 for text
  - [ ] Focus indicators visible on all interactive elements
  - [ ] Semantic HTML (headings, landmarks, lists)
  - [ ] Alternative text for images and icons
  - [ ] Form labels and error messages accessible

**MUST**: Accessibility tests MUST be included in QA process (automated + manual).

**SHOULD**: Usability testing SHOULD include users with disabilities when possible.

**MUST NOT**: Accessibility MUST NOT be treated as "nice to have"—it is a requirement.

### Article 27: Browser and Device Support

**MUST** (Phase 2+): Desktop GUI MUST support:
  - Windows 10+ (Electron or native)
  - macOS 11+ (Electron or native)
  - Linux (Ubuntu 20.04+, Electron or web-based)

**MUST** (Phase 3+): Mobile app MUST support:
  - iOS 15+ (latest 3 versions)
  - Android 10+ (API level 29+)

**SHOULD**: The system SHOULD gracefully degrade on older platforms (show warnings, disable unsupported features).

**MUST NOT**: The system MUST NOT silently fail or display broken UI on unsupported platforms—detect and warn users.

## Technical Debt Policy

### Article 28: When Technical Debt is Acceptable

**ACCEPTABLE DEBT**:
  - **Prototyping shortcuts** (Phase 1): Hardcoded defaults, simplified algorithms, mock data
  - **Deferred optimizations**: Features work but could be faster (if performance thresholds still met)
  - **Incomplete edge case handling**: Rare scenarios not yet covered (documented as known issues)
  - **Temporary UI placeholders** (Phase 1-2): Console output instead of rich UI

**MUST**: All acceptable debt MUST be:
  - Documented in code comments (e.g., `// TODO: Replace hardcoded value with config`)
  - Tracked in issue tracker (labeled "tech-debt")
  - Assigned to a future phase for repayment

### Article 29: Debt Documentation Requirements

**MUST**: Technical debt MUST be documented with:
  - **What**: What was compromised (code quality, feature completeness, performance)
  - **Why**: Why it was necessary (unblock testing, avoid premature optimization)
  - **When**: Which phase will address it
  - **Risk**: What breaks if not repaid (poor UX, security vulnerability, scalability limit)

**Format** (code comment):
```
// DEBT: [Brief description]
// Why: [Reason for shortcut]
// Repay: [Phase X or issue #123]
// Risk: [Impact if not fixed]
```

**Format** (issue tracker):
```
Title: [DEBT] [Brief description]
Labels: tech-debt, phase-X
Body:
  - What was compromised: [description]
  - Why it was necessary: [justification]
  - Repayment plan: [which phase, what needs to happen]
  - Risk if not repaid: [consequences]
```

### Article 30: Debt Repayment Schedule

**MUST**: Technical debt MUST be reviewed at each phase gate.

**MUST**: High-risk debt (security, privacy, data loss) MUST be repaid in the NEXT phase.

**SHOULD**: Low-risk debt (code style, minor optimizations) SHOULD be repaid within 2 phases or removed as obsolete.

**MUST**: Debt repayment MUST be prioritized in sprint planning—allocate 10-20% of sprint capacity to debt reduction.

**MUST NOT**: Debt MUST NOT be carried beyond Phase 3 without explicit re-approval and risk assessment.

### Article 31: Maximum Debt Threshold

**MUST**: The project MUST NOT exceed:
  - 20% of code flagged with `// DEBT` comments
  - 50 open tech-debt issues
  - 30% test coverage gaps (relative to target 80%)

**MUST**: If thresholds are exceeded:
  - Freeze new feature work until debt is reduced
  - Hold retrospective to identify root causes (rushing, poor planning, etc.)
  - Update processes to prevent recurrence

**MUST NOT**: Debt thresholds MUST NOT be raised to "make room" for more debt—address the debt instead.

## Dependency Management

### Article 32: Approved Technology Stack

**MUST**: The following technology stack is APPROVED for StudyFlow:

**Core Technologies** (required):
  - **Language**: Python 3.11+ (for AI/ML libraries, rapid prototyping)
  - **Database**: SQLite (Phase 1-3), PostgreSQL (Phase 4+)
  - **Testing**: pytest (unit, integration, contract tests)

**UI Technologies** (Phase 2+):
  - **Desktop**: Electron + React (cross-platform) OR native (Swift/Kotlin)
  - **Mobile** (Phase 3+): React Native OR native (Swift/Kotlin)

**Cloud Technologies** (Phase 4+):
  - **Backend**: FastAPI or Flask (Python-based APIs)
  - **Hosting**: AWS, Google Cloud, or Azure (to be decided)
  - **Auth**: OAuth 2.0, JWT

**AI/ML Libraries**:
  - **LLM Integration**: OpenAI API, Anthropic API, or local models (Ollama)
  - **NLP**: spaCy, transformers (if local processing needed)

**MUST**: Deviations from this stack MUST be approved via ADR.

### Article 33: Evaluating New Dependencies

**MUST**: Before adding a new library or framework, answer:
  1. **Problem**: What problem does this solve that cannot be solved with existing dependencies or simple code?
  2. **Alternatives**: What simpler alternatives were considered (e.g., writing 20 lines of code vs. adding a library)?
  3. **Maintenance**: Is the library actively maintained (commits in last 6 months)?
  4. **License**: Is the license compatible (MIT, Apache 2.0, BSD)? GPL requires approval.
  5. **Security**: Are there known vulnerabilities (check npm audit, pip-audit, GitHub advisories)?
  6. **Size**: How much does this add to bundle size (mobile/desktop apps)?

**MUST**: Large dependencies (>1MB, or adds >10 transitive deps) MUST be approved by Technical Lead.

**MUST NOT**: Dependencies with known high-severity vulnerabilities MUST NOT be added.

### Article 34: Version Update Policy

**MUST**: Dependencies MUST be updated:
  - **Security patches**: Immediately (within 48 hours of disclosure)
  - **Minor versions**: Monthly (or as needed for bug fixes)
  - **Major versions**: Quarterly (with testing and compatibility verification)

**MUST**: Dependency updates MUST include:
  - Changelog review (breaking changes, new features, deprecations)
  - Test suite run (verify nothing breaks)
  - Rollback plan (pin previous version if update causes issues)

**SHOULD**: Use automated dependency update tools (Dependabot, Renovate) to detect outdated packages.

**MUST NOT**: Dependency updates MUST NOT be blindly merged without testing.

### Article 35: Security Vulnerability Response

**MUST**: Security vulnerabilities MUST be triaged within **24 hours** of discovery:
  - **Critical** (RCE, auth bypass, data leak): Patch immediately, deploy hotfix
  - **High** (XSS, CSRF, privilege escalation): Patch within 7 days
  - **Medium** (information disclosure, DoS): Patch within 30 days
  - **Low** (minor issues): Patch in next release cycle

**MUST**: Security patches MUST follow this process:
  1. Confirm vulnerability (reproduce, assess impact)
  2. Identify affected versions
  3. Apply patch or workaround
  4. Test thoroughly (no regressions)
  5. Deploy (hotfix for critical, regular release for lower severity)
  6. Notify users (if user action required)
  7. Document in security advisory (if public disclosure)

**MUST**: Security vulnerabilities in third-party dependencies MUST be addressed by:
  - Updating to patched version (preferred)
  - Applying vendor patch manually (if update unavailable)
  - Removing dependency (if no patch available and risk is high)

**MUST NOT**: Known security vulnerabilities MUST NOT be ignored or deferred without documented risk acceptance.

## Amendment Process

### Article 36: Proposing Constitution Changes

**MUST**: Constitution amendments MUST be proposed via:
  1. Create an issue titled "[CONSTITUTION] [Brief description of change]"
  2. Describe:
     - **What**: Which article(s) are affected
     - **Why**: What problem does this change solve
     - **Impact**: How does this affect existing code, processes, or decisions
  3. Propose specific wording changes (old vs. new text)
  4. Tag Project Lead and Technical Lead for review

**SHOULD**: Amendments SHOULD be proposed when:
  - Current rules are blocking productive work
  - New requirements emerge (e.g., regulatory compliance)
  - Rules are ambiguous or contradictory
  - Process improvements are identified

**MUST NOT**: Amendments MUST NOT be proposed to "work around" inconvenient rules—address the root cause instead.

### Article 37: Review and Approval Process

**MUST**: Constitution amendments MUST be reviewed by:
  - **Project Lead**: Approves scope and priority alignment
  - **Technical Lead**: Approves technical feasibility and impact
  - **Team Consensus**: All active contributors vote (majority approval required)

**MUST**: Amendment reviews MUST consider:
  - Alignment with StudyFlow's mission (help students succeed)
  - Impact on user sovereignty and privacy
  - Backward compatibility with existing code and processes
  - Clarity and enforceability of proposed wording

**MUST**: Approved amendments MUST be:
  - Merged into `constitution.md` with version bump (Article 38)
  - Announced to all contributors (meeting, Slack, email)
  - Reflected in dependent templates (plan, spec, tasks)

**MUST NOT**: Amendments MUST NOT be merged without documented approval.

### Article 38: Version Control of the Constitution

**MUST**: The constitution MUST use semantic versioning:
  - **MAJOR**: Breaking changes (remove articles, redefine core principles, incompatible with previous version)
  - **MINOR**: Additions (new articles, expanded guidance, clarifications)
  - **PATCH**: Typo fixes, formatting, non-semantic improvements

**MUST**: Each amendment MUST update:
  - Version number (footer of constitution.md)
  - "Last Amended" date (footer of constitution.md)
  - Sync Impact Report (HTML comment at top of file)

**MUST**: Constitution history MUST be preserved via Git (never force-push or rewrite history).

**SHOULD**: Major amendments SHOULD be tagged in Git (e.g., `constitution-v2.0.0`).

**MUST NOT**: The constitution MUST NOT be edited without going through the amendment process (Article 36-37).

## Governance

This constitution is the **supreme governing document** for StudyFlow development. It supersedes all other practices, preferences, or conventions not explicitly documented here.

**Compliance Expectations**:
  - All code contributions MUST comply with this constitution (verified during code review)
  - All architectural decisions MUST reference relevant articles (ADRs cite constitution)
  - All phase gates MUST verify constitutional compliance (checklist in phase review)

**Enforcement**:
  - PRs violating the constitution MUST be rejected with clear citation (e.g., "Violates Article 2: User Sovereignty")
  - Repeated violations indicate process failures—hold retrospective to address root causes
  - Constitution violations in production code MUST be treated as high-priority bugs

**Living Document**:
  - This constitution MUST evolve as StudyFlow grows (see Amendment Process, Articles 36-38)
  - Ambiguities or contradictions MUST be resolved via amendments (not ignored)
  - Feedback from contributors MUST be solicited regularly (retrospectives, surveys)

**Complexity Justification**:
  - When rules conflict (e.g., "move fast" vs. "test everything"), this constitution provides the tiebreaker
  - Complexity (new patterns, abstractions, dependencies) MUST be justified by citing articles (e.g., "Article 7 forbids this pattern unless...")
  - "We've always done it this way" is NOT a valid justification—cite constitution or propose amendment

**Runtime Development Guidance**:
  - For agent-specific development guidance, see `CLAUDE.md` (Claude Code AI-specific instructions)
  - For general development workflows, see `README.md`
  - For feature-specific planning, see templates in `.specify/templates/`

---

**Version**: 1.0.0 | **Ratified**: 2025-12-14 | **Last Amended**: 2025-12-14
