# AI Agents Service Contracts

## Overview

The AI Agents are backend services that analyze user data and generate intelligent recommendations. Unlike HTTP API endpoints, agents are invoked programmatically from within the backend application and communicate via well-defined input/output contracts. Both agents process asynchronously and update the activity stream when new insights are generated.

---

## Agent 1: Strategist (Priority Analysis)

### Purpose
Analyzes a user's task portfolio and generates priority recommendations based on urgency, importance, difficulty, and workload distribution.

### Input Contract

```typescript
interface StrategistInput {
  user_id: string;
  tasks: Task[];
  courses: Course[];
  preferences?: StrategistPreferences;
  context?: AnalysisContext;
}

interface Task {
  id: string;
  title: string;
  description?: string;
  due_date: string;           // ISO 8601
  priority: "high" | "medium" | "low";
  estimated_time_minutes: number;
  completed: boolean;
  completed_at?: string;
  course_id: string;
}

interface Course {
  id: string;
  name: string;
  color: string;
}

interface StrategistPreferences {
  // Learning preferences (future expansion)
  learning_style?: string;    // visual, auditory, kinesthetic
  timezone?: string;           // IANA timezone (future)
  max_daily_hours?: number;   // Maximum study hours per day
}

interface AnalysisContext {
  current_timestamp: string;  // ISO 8601
  analysis_trigger?: string;  // "manual" | "scheduled" | "task_change"
}
```

### Output Contract

```typescript
interface StrategistOutput {
  user_id: string;
  generated_at: string;                  // ISO 8601
  analysis_id: string;                   // Unique ID for this analysis run
  priority_recommendations: PriorityRecommendation[];
  summary: string;                       // Human-readable summary of strategy
  confidence_score: number;              // 0.0 - 1.0
  reasoning: ReasoningDetails;
  metadata: AnalysisMetadata;
}

interface PriorityRecommendation {
  task_id: string;
  recommended_priority: "high" | "medium" | "low";
  current_priority: "high" | "medium" | "low";
  urgency_score: number;                 // 0.0 - 1.0 (higher = more urgent)
  importance_score: number;              // 0.0 - 1.0 (higher = more important)
  difficulty_score: number;              // 0.0 - 1.0 (higher = more difficult)
  reason: string;                        // Why this priority is recommended
  affected_by: string[];                 // List of factors: ["deadline", "difficulty", "course_load", ...]
  confidence: number;                    // 0.0 - 1.0 (confidence in this recommendation)
}

interface ReasoningDetails {
  overall_strategy: string;              // Big picture strategy explanation
  workload_balance: {
    total_pending_tasks: number;
    tasks_due_soon: number;             // Tasks due within 48 hours
    high_priority_count: number;
    medium_priority_count: number;
    low_priority_count: number;
    estimated_total_hours: number;      // Sum of estimated_time_minutes / 60
  };
  per_course_analysis: CourseAnalysis[];
}

interface CourseAnalysis {
  course_id: string;
  course_name: string;
  task_count: number;
  completion_rate: number;              // 0.0 - 1.0
  average_urgency: number;
  recommendation: string;
}

interface AnalysisMetadata {
  tasks_analyzed: number;
  completed_tasks: number;
  overdue_tasks: number;
  tasks_due_within_24h: number;
  tasks_due_within_7d: number;
  computation_time_ms: number;
  algorithm_version: string;             // e.g., "strategist-v1.0"
}
```

### Processing Rules

1. **Urgency Calculation**:
   - Time to deadline: Higher urgency as deadline approaches (exponential curve)
   - Days until due:
     - <24 hours: urgency = 1.0
     - 1-2 days: urgency = 0.8-0.9
     - 3-7 days: urgency = 0.6-0.7
     - >7 days: urgency = 0.3-0.5

2. **Importance Calculation**:
   - Based on current priority level:
     - "high" = 1.0
     - "medium" = 0.6
     - "low" = 0.3
   - Adjusted by course criticality (future: if course has prerequisite impact)

3. **Difficulty Adjustment**:
   - Tasks with longer estimated_time_minutes are considered more difficult
   - Logarithmic scale: difficulty = log(estimated_time_minutes + 1) / log(1440)
   - Capped at 1.0

4. **Workload Balancing**:
   - If user has >5 high-priority tasks, recommend consolidating some to medium
   - If user has uneven course workload (one course >> others), recommend spreading effort
   - If total estimated hours > 24 in next 48 hours, recommend prioritizing ruthlessly

5. **Priority Determination Logic**:
   ```
   IF urgency >= 0.8:
     recommended_priority = "high"
   ELSE IF urgency >= 0.5 OR importance >= 0.7:
     recommended_priority = "medium"
   ELSE:
     recommended_priority = "low"

   // Exceptions for workload balancing:
   IF current_priority == recommended_priority:
     confidence += 0.2
   IF conflicts with course balance goals:
     adjust confidence down by 0.1
   ```

### Error Handling

```typescript
interface StrategistError {
  type: "InvalidInput" | "ProcessingError" | "NoTasksProvided";
  message: string;
  error_code: string;
  timestamp: string;
}
```

**Error Scenarios**:
- `InvalidInput`: user_id missing, malformed task data
- `ProcessingError`: Algorithm crash, unexpected data format
- `NoTasksProvided`: User has no tasks (return default safe output)

**Error Response** (for no tasks):
```typescript
interface StrategistOutput {
  user_id: string;
  generated_at: string;
  analysis_id: string;
  priority_recommendations: [],
  summary: "No tasks to analyze. Create your first task to get recommendations.",
  confidence_score: 0,
  reasoning: {
    overall_strategy: "No strategy available with zero tasks",
    workload_balance: {
      total_pending_tasks: 0,
      // ... all zeros
    },
    per_course_analysis: []
  },
  metadata: { tasks_analyzed: 0, /* ... */ }
}
```

### Invocation Points

The Strategist is invoked:
1. **On demand**: User clicks "Analyze my priorities" button
2. **Scheduled**: Every 6 hours or on user preference
3. **On task changes**: When task is created, updated, or completed
4. **On deadline approach**: When task enters 24-hour window

### Activity Stream Entry

When Strategist completes analysis:
```typescript
interface ActivityEntry {
  id: string;
  user_id: string;
  type: "strategist_analysis";
  title: "Strategist updated task priorities";
  description: "Analyzed 8 tasks. 3 tasks reprioritized based on deadlines and workload.";
  timestamp: string;
  metadata: {
    analysis_id: string;
    tasks_reprioritized: number;
    summary: string;
  };
  link_to_task?: null;  // Strategist recommendations apply globally
}
```

---

## Agent 2: Timekeeper (Schedule Optimization)

### Purpose
Analyzes tasks and generates schedule optimization recommendations by suggesting optimal time blocks for task work based on deadlines, estimated effort, user availability, and workload distribution.

### Input Contract

```typescript
interface TimekeeperInput {
  user_id: string;
  tasks: Task[];
  courses: Course[];
  availability?: AvailabilityWindow[];
  preferences?: TimekeeperPreferences;
  context?: AnalysisContext;
}

interface Task {
  id: string;
  title: string;
  due_date: string;                // ISO 8601
  priority: "high" | "medium" | "low";
  estimated_time_minutes: number;
  completed: boolean;
  course_id: string;
  strategist_priority?: "high" | "medium" | "low";  // From Strategist agent
}

interface AvailabilityWindow {
  day_of_week: number;             // 0=Sunday, 1=Monday, ..., 6=Saturday
  start_time: string;              // HH:MM format (24-hour)
  end_time: string;                // HH:MM format (24-hour)
  availability_type: "available" | "blocked";
}

interface TimekeeperPreferences {
  timezone?: string;               // IANA timezone (future)
  preferred_study_duration?: number;  // Minutes (30-180 recommended)
  break_frequency_minutes?: number;   // Minutes between study blocks
  max_consecutive_hours?: number;     // Maximum consecutive study hours
}

interface AnalysisContext {
  current_timestamp: string;       // ISO 8601
  planning_horizon_days?: number;  // Default: 7 days
  analysis_trigger?: string;
}
```

### Output Contract

```typescript
interface TimekeeperOutput {
  user_id: string;
  generated_at: string;                      // ISO 8601
  analysis_id: string;
  schedule_suggestions: ScheduleSuggestion[];
  summary: string;                           // Human-readable overview
  feasibility_score: number;                 // 0.0 - 1.0 (can user complete all tasks?)
  reasoning: TimekeeperReasoning;
  metadata: ScheduleMetadata;
}

interface ScheduleSuggestion {
  task_id: string;
  task_title: string;
  due_date: string;                          // ISO 8601
  suggested_start_date: string;              // ISO 8601 (recommended day to start)
  suggested_time_blocks: TimeBlock[];
  total_scheduled_hours: number;             // Sum of all time blocks
  rationale: string;
  confidence: number;                        // 0.0 - 1.0
  dependencies?: string[];                   // Task IDs that should be done first
}

interface TimeBlock {
  start_time: string;                        // ISO 8601 datetime
  end_time: string;                          // ISO 8601 datetime
  duration_minutes: number;
  focus_area?: string;                       // e.g., "Read chapters 1-3", "Solve practice problems"
  break_after?: boolean;                     // Whether to suggest break after this block
}

interface TimekeeperReasoning {
  overall_approach: string;
  scheduling_strategy: string;               // e.g., "Backload approach: urgent tasks first"
  estimated_total_hours: number;
  available_study_hours: number;             // In planning horizon
  workload_distribution: {
    tasks_due_today: number;
    tasks_due_within_3_days: number;
    tasks_due_within_7_days: number;
    tasks_due_after_7_days: number;
  };
  potential_conflicts: Conflict[];
  recommendations: string[];
}

interface Conflict {
  type: string;                              // "time_crunch" | "no_time" | "unrealistic"
  severity: "low" | "medium" | "high";
  description: string;
  affected_task_ids: string[];
  suggested_mitigation: string;
}

interface ScheduleMetadata {
  tasks_scheduled: number;
  tasks_not_scheduled: number;              // Due to no available time
  planning_horizon_start: string;           // ISO 8601
  planning_horizon_end: string;             // ISO 8601
  total_available_hours: number;
  total_required_hours: number;
  utilization_rate: number;                 // 0.0 - 1.0
  computation_time_ms: number;
  algorithm_version: string;
}
```

### Scheduling Algorithm

1. **Task Prioritization** (uses Strategist output if available):
   - Order tasks by due_date (soonest first)
   - Within same due_date, use Strategist priority or task priority
   - Uncompleted tasks only

2. **Time Block Generation**:
   - Ideal session: 60-90 minutes of focused work
   - Break every 90 minutes: 10-15 minute rest
   - Avoid scheduling after 10 PM or before 7 AM (future: make configurable)
   - Respect availability windows

3. **Feasibility Calculation**:
   - Sum all estimated_time_minutes for pending tasks
   - Calculate available study hours in planning horizon
   - feasibility_score = min(1.0, available_hours / required_hours)
   - If < 0.5: Mark as "time crunch" in conflicts
   - If < 0.1: Mark as "impossible without extending deadlines"

4. **Backfill Strategy**:
   - Start scheduling tasks due soonest
   - Work backward from deadline: due_date - estimated_time_minutes = latest_start_date
   - Schedule as late as possible while leaving buffer (1 day for review/revision)
   - Backfill remaining capacity with lower-priority tasks

5. **Load Balancing**:
   - Avoid overloading single day (max 6 hours recommended)
   - Spread tasks across multiple days if possible
   - Consider course balance: don't cluster all tasks from one course on same day

### Error Handling

```typescript
interface TimekeeperError {
  type: "InvalidInput" | "ProcessingError" | "NoTasksProvided" | "ImpossibleSchedule";
  message: string;
  error_code: string;
  timestamp: string;
}
```

**Error Scenarios**:
- `InvalidInput`: Missing required fields, invalid dates
- `ImpossibleSchedule`: All tasks due tomorrow, no time available
- `NoTasksProvided`: User has no pending tasks

**Error Response** (for no tasks):
```typescript
interface TimekeeperOutput {
  user_id: string;
  generated_at: string;
  analysis_id: string;
  schedule_suggestions: [],
  summary: "No pending tasks to schedule.",
  feasibility_score: 1.0,
  reasoning: {
    overall_approach: "No scheduling needed",
    schedule_strategy: "N/A",
    // ... zeros for all counts
  },
  metadata: { tasks_scheduled: 0, /* ... */ }
}
```

### Invocation Points

The Timekeeper is invoked:
1. **On demand**: User clicks "Optimize my schedule" button
2. **When task priorities change**: After Strategist analysis completes
3. **When new urgent task added**: If task due <48 hours
4. **Daily refresh**: Early morning (7 AM user timezone, future)

### Activity Stream Entry

When Timekeeper completes analysis:
```typescript
interface ActivityEntry {
  id: string;
  user_id: string;
  type: "timekeeper_schedule";
  title: "Timekeeper optimized your schedule";
  description: "Scheduled 5 tasks across next 7 days. Time crunch alert: 2 tasks due this week require 12 hours but only 8 hours available.";
  timestamp: string;
  metadata: {
    analysis_id: string;
    tasks_scheduled: number;
    feasibility_score: number;
    conflicts_detected: number;
  };
  link_to_task?: null;  // Timekeeper recommendations apply globally
}
```

---

## Agent Communication & Synchronization

### Inter-Agent Flow
```
1. User creates/updates task
   ↓
2. Backend triggers Strategist analysis
   ↓
3. Strategist returns priority recommendations
   ↓
4. Backend updates activity stream with Strategist insights
   ↓
5. Backend automatically triggers Timekeeper analysis
   ↓
6. Timekeeper uses Strategist output to inform scheduling
   ↓
7. Backend updates activity stream with Timekeeper suggestions
```

### Data Passing Between Agents
- Strategist output (`priority_recommendations`) is passed to Timekeeper
- Timekeeper uses Strategist priority to break ties in scheduling
- Both agents write independently to activity stream
- Both agents are invoked asynchronously (don't block user interactions)

---

## Shared Data Structures

### Common Error Response Format
```typescript
interface AgentError {
  status: "error";
  agent: "strategist" | "timekeeper";
  error_code: string;
  message: string;
  timestamp: string;
  user_id: string;
}
```

### Common Success Response Format
```typescript
interface AgentSuccess<T> {
  status: "success";
  agent: "strategist" | "timekeeper";
  data: T;
  timestamp: string;
  user_id: string;
}
```

---

## Backend Integration Points

### FastAPI Service Layer
```python
# Pseudo-code for backend integration

async def analyze_user_priority(user_id: str) -> StrategistOutput:
    """Invoke Strategist agent"""
    tasks = await db.get_user_tasks(user_id)
    courses = await db.get_user_courses(user_id)

    strategist = Strategist()
    output = await strategist.analyze(
        user_id=user_id,
        tasks=tasks,
        courses=courses
    )

    # Store analysis for later retrieval
    await db.store_analysis(output)

    # Create activity stream entry
    await activity_stream.log_strategist_analysis(output)

    return output

async def analyze_user_schedule(user_id: str) -> TimekeeperOutput:
    """Invoke Timekeeper agent"""
    tasks = await db.get_user_tasks(user_id)
    courses = await db.get_user_courses(user_id)

    # Get latest Strategist analysis to inform scheduling
    strategist_output = await db.get_latest_analysis(user_id, "strategist")

    timekeeper = Timekeeper()
    output = await timekeeper.analyze(
        user_id=user_id,
        tasks=tasks,
        courses=courses,
        strategist_insights=strategist_output
    )

    # Store analysis
    await db.store_analysis(output)

    # Create activity stream entry
    await activity_stream.log_timekeeper_analysis(output)

    return output
```

### API Endpoints for Agent Results
```
GET /api/v1/agents/strategist/latest     → Latest Strategist analysis
GET /api/v1/agents/timekeeper/latest     → Latest Timekeeper analysis
GET /api/v1/activity-stream              → Combined agent activity
POST /api/v1/agents/strategist/analyze   → Trigger Strategist manually
POST /api/v1/agents/timekeeper/schedule  → Trigger Timekeeper manually
```

---

## Performance Requirements

- **Strategist Analysis**: <2 seconds for typical workload (50 tasks, 10 courses)
- **Timekeeper Analysis**: <10 seconds for typical workload
- **Both agents run asynchronously**: User interactions not blocked
- **Results cached**: Reuse analysis for 1 hour unless task data changes
- **No concurrent analyses**: Queue multiple requests, process one at a time per user

---

## Testing Strategy

### Unit Tests
- Test priority calculation formulas with various task configurations
- Test schedule generation with different availability windows
- Test conflict detection and feasibility scoring
- Test error handling (no tasks, invalid data)

### Integration Tests
- Test Strategist → Activity Stream logging
- Test Timekeeper using Strategist output
- Test task changes triggering agent re-analysis
- Test concurrent analysis requests (queueing)

### Contract Tests
- Validate all Strategist input/output against schema
- Validate all Timekeeper input/output against schema
- Test error responses match contract

### E2E Tests
- User creates task → Strategist analyzes → Timekeeper schedules (full pipeline)
- User manually triggers analysis → results displayed in dashboard
- Multiple rapid task changes → agents handle efficiently

---

## Future Extensions

### Phase 2+ Agents
- **Prioritizer**: Helps users resolve conflicting priorities
- **Coach**: Provides personalized study tips and encouragement
- **Reminder**: Proactive notifications for approaching deadlines
- **Educator**: Generates study materials and explanations

### Advanced Features
- **Timezone Awareness**: Account for student timezone in scheduling
- **Learning Analytics**: Track study patterns and adjust recommendations
- **Collaboration**: (Future) Agents account for group projects
- **API Integration**: Import deadlines from Canvas, Google Calendar
