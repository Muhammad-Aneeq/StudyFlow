# AI Strategist API Contract

**Version**: 1.0.0
**Base URL**: `/api/v1/ai`
**Authentication**: JWT Bearer Token (required)

## Overview

The AI Strategist API provides intelligent task prioritization recommendations based on multi-factor analysis. The Strategist AI agent analyzes tasks using urgency, importance, difficulty, and workload distribution to generate actionable priority recommendations.

### Algorithm Overview

**Priority Score Formula:**
```
total_score = (urgency × 0.4) + (importance × 0.3) + (difficulty × 0.2) + (workload × 0.1)
```

**Factor Calculations:**

1. **Urgency (40% weight)** - Days until due date:
   - Overdue: 1.0
   - Due today: 0.95
   - Due tomorrow: 0.9
   - Due in 2-3 days: 0.8
   - Due in 4-7 days: 0.6
   - Due in 8-14 days: 0.4
   - Due in 15+ days: 0.2
   - No due date: 0.0

2. **Importance (30% weight)** - User-defined (1-5 scale):
   - Importance 5: 1.0
   - Importance 4: 0.8
   - Importance 3: 0.6 (default)
   - Importance 2: 0.4
   - Importance 1: 0.2

3. **Difficulty (20% weight)** - Estimated time:
   - 4+ hours (240+ min): 1.0
   - 2-4 hours (121-240 min): 0.8
   - 1-2 hours (61-120 min): 0.6
   - 30-60 minutes: 0.4
   - Under 30 minutes: 0.2
   - No estimate: 0.5 (default)

4. **Workload Distribution (10% weight)** - Course balance:
   - Task in most loaded course: 1.0
   - Task in least loaded course: proportional (count/max_count)
   - Task without course: 0.5 (default)

**Caching:** Insights expire after 24 hours to ensure recommendations stay current.

---

## Endpoints

### 1. Get Latest Strategist Insights

**Endpoint:** `GET /api/v1/ai/strategist/insights`

Retrieves the most recent non-expired priority recommendations for the authenticated user.

**Authentication:** Required (JWT Bearer Token)

**Response:** `200 OK`

```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "recommendations": [
    {
      "task_id": "123e4567-e89b-12d3-a456-426614174001",
      "task_title": "Complete assignment 3",
      "current_priority": "MEDIUM",
      "recommended_priority": "HIGH",
      "score": 0.87,
      "factors": {
        "urgency": 0.9,
        "importance": 1.0,
        "difficulty": 0.8,
        "workload": 1.0
      }
    }
  ],
  "reasoning": "Focus on 'Complete assignment 3' first due to its imminent deadline (due in 2 days) and high importance rating. This task requires significant effort (4 hours estimated) and is in your most loaded course.",
  "confidence_score": 1.0,
  "created_at": "2025-12-16T10:00:00Z",
  "expires_at": "2025-12-17T10:00:00Z"
}
```

**Response:** `404 Not Found`

```json
{
  "detail": "No valid Strategist insights found. Trigger analysis to generate recommendations.",
  "error_code": "INSIGHT_NOT_FOUND"
}
```

**Response:** `401 Unauthorized`

```json
{
  "detail": "Not authenticated. Please provide a valid access token."
}
```

---

### 2. Trigger Strategist Analysis

**Endpoint:** `POST /api/v1/ai/strategist/analyze`

Analyzes user's incomplete tasks and generates fresh priority recommendations.

**Authentication:** Required (JWT Bearer Token)

**Request Body** (optional):

```json
{
  "force_refresh": false
}
```

**Parameters:**
- `force_refresh` (boolean, optional, default: `false`): Force new analysis even if valid cached insight exists

**Behavior:**
- If `force_refresh=false` and valid cached insight exists: returns cached insight (faster)
- If `force_refresh=true` or no valid cached insight: generates new analysis (slower)
- Only analyzes incomplete tasks (completed tasks are ignored)
- Results are cached for 24 hours

**Response:** `200 OK`

```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "recommendations": [
    {
      "task_id": "123e4567-e89b-12d3-a456-426614174001",
      "task_title": "Complete assignment 3",
      "current_priority": "MEDIUM",
      "recommended_priority": "HIGH",
      "score": 0.87,
      "factors": {
        "urgency": 0.9,
        "importance": 1.0,
        "difficulty": 0.8,
        "workload": 1.0
      }
    },
    {
      "task_id": "123e4567-e89b-12d3-a456-426614174002",
      "task_title": "Research paper outline",
      "current_priority": "MEDIUM",
      "recommended_priority": "MEDIUM",
      "score": 0.56,
      "factors": {
        "urgency": 0.4,
        "importance": 0.8,
        "difficulty": 0.6,
        "workload": 0.5
      }
    }
  ],
  "reasoning": "'Complete assignment 3' should be prioritized due to its due tomorrow deadline. 'Research paper outline' is important but less urgent (due in 14 days). You have 2 tasks requiring attention. Focus on completing the top priorities first to build momentum.",
  "confidence_score": 1.0,
  "created_at": "2025-12-16T10:15:00Z",
  "expires_at": "2025-12-17T10:15:00Z"
}
```

**Edge Cases:**

**No incomplete tasks:**
```json
{
  "id": "00000000-0000-0000-0000-000000000000",
  "recommendations": [],
  "reasoning": "No incomplete tasks found. Great job staying on top of your work!",
  "confidence_score": 1.0,
  "created_at": "2025-12-16T10:15:00Z",
  "expires_at": "2025-12-17T10:15:00Z"
}
```

**Response:** `401 Unauthorized`

```json
{
  "detail": "Not authenticated. Please provide a valid access token."
}
```

---

### 3. Get Strategist Insights History

**Endpoint:** `GET /api/v1/ai/strategist/insights/history?limit=10`

Retrieves historical Strategist insights for the authenticated user (including expired), ordered by creation date.

**Authentication:** Required (JWT Bearer Token)

**Query Parameters:**
- `limit` (integer, optional, default: `10`): Maximum number of insights to return (1-100)

**Response:** `200 OK`

```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "recommendations": [...],
    "reasoning": "...",
    "confidence_score": 1.0,
    "created_at": "2025-12-16T10:00:00Z",
    "expires_at": "2025-12-17T10:00:00Z"
  },
  {
    "id": "123e4567-e89b-12d3-a456-426614174010",
    "recommendations": [...],
    "reasoning": "...",
    "confidence_score": 1.0,
    "created_at": "2025-12-15T08:00:00Z",
    "expires_at": "2025-12-16T08:00:00Z"
  }
]
```

**Response:** `401 Unauthorized`

```json
{
  "detail": "Not authenticated. Please provide a valid access token."
}
```

---

## Data Models

### StrategistInsightResponse

```typescript
interface StrategistInsightResponse {
  id: string;                           // UUID
  recommendations: PriorityRecommendation[];
  reasoning: string;                    // Human-readable explanation
  confidence_score: number;             // 0.0-1.0 (currently always 1.0)
  created_at: string;                   // ISO 8601 datetime (UTC)
  expires_at: string;                   // ISO 8601 datetime (UTC, 24h after created_at)
}
```

### PriorityRecommendation

```typescript
interface PriorityRecommendation {
  task_id: string;                      // UUID
  task_title: string;                   // Max 200 chars
  current_priority: "LOW" | "MEDIUM" | "HIGH";
  recommended_priority: "LOW" | "MEDIUM" | "HIGH";
  score: number;                        // 0.0-1.0 (weighted priority score)
  factors: PriorityFactors;
}
```

### PriorityFactors

```typescript
interface PriorityFactors {
  urgency: number;                      // 0.0-1.0 (40% weight)
  importance: number;                   // 0.0-1.0 (30% weight)
  difficulty: number;                   // 0.0-1.0 (20% weight)
  workload: number;                     // 0.0-1.0 (10% weight)
}
```

### StrategistAnalyzeRequest

```typescript
interface StrategistAnalyzeRequest {
  force_refresh?: boolean;              // Default: false
}
```

---

## Error Responses

All errors follow standard format:

```typescript
interface ErrorResponse {
  detail: string;                       // Human-readable error message
  error_code?: string;                  // Machine-readable error code
}
```

**Common Error Codes:**
- `INSIGHT_NOT_FOUND`: No valid insights exist
- `UNAUTHORIZED`: Missing or invalid JWT token
- `VALIDATION_ERROR`: Request validation failed

---

## Usage Examples

### Example 1: Get Latest Insights

```bash
curl -X GET "https://api.studyflow.com/api/v1/ai/strategist/insights" \
  -H "Authorization: Bearer <jwt_token>"
```

### Example 2: Trigger Analysis (Use Cached)

```bash
curl -X POST "https://api.studyflow.com/api/v1/ai/strategist/analyze" \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{"force_refresh": false}'
```

### Example 3: Force Fresh Analysis

```bash
curl -X POST "https://api.studyflow.com/api/v1/ai/strategist/analyze" \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{"force_refresh": true}'
```

### Example 4: Get Historical Insights

```bash
curl -X GET "https://api.studyflow.com/api/v1/ai/strategist/insights/history?limit=5" \
  -H "Authorization: Bearer <jwt_token>"
```

---

## Performance Considerations

1. **Caching:** Insights are cached for 24 hours to reduce computation overhead. Use `force_refresh=false` (default) for optimal performance.

2. **Analysis Time:**
   - Cached insights: < 100ms
   - Fresh analysis: 200-500ms (depends on number of tasks)

3. **Rate Limiting:** Consider implementing rate limiting on POST `/analyze` endpoint to prevent abuse (e.g., max 10 requests per minute per user).

4. **Database Queries:**
   - GET endpoints use indexed queries (user_id, expires_at)
   - POST endpoint fetches incomplete tasks only
   - All queries are optimized with proper indexes

---

## Security Considerations

1. **Authentication:** All endpoints require valid JWT Bearer token
2. **Authorization:** Users can only access their own insights (enforced by user_id from JWT)
3. **Data Isolation:** Complete separation between user accounts
4. **No PII Exposure:** Only task IDs, titles, and priority data exposed (no personal information)
5. **Input Validation:** All inputs validated using Pydantic schemas

---

## Testing

### Unit Tests
- `tests/unit/test_strategist_service.py`: 27 tests covering all scoring functions

### Integration Tests
- `tests/integration/test_strategist_flow.py`: 5 tests covering complete workflows

**Test Coverage:** 83% for StrategistService (app/services/strategist.py)

---

## Changelog

### Version 1.0.0 (2025-12-16)
- Initial release
- GET `/strategist/insights` - Get latest insights
- POST `/strategist/analyze` - Trigger analysis
- GET `/strategist/insights/history` - Get historical insights
- Algorithm: Urgency (40%), Importance (30%), Difficulty (20%), Workload (10%)
- 24-hour insight expiration
- Complete test coverage (unit + integration)
