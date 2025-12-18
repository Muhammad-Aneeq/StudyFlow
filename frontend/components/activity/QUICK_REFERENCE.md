# Activity Stream - Quick Reference Guide

## Quick Start

### 1. Import and Use
```tsx
import { ActivityStream } from '@/components/activity'

<ActivityStream />
```

### 2. With Custom Props
```tsx
<ActivityStream
  refreshInterval={30000}  // 30 seconds (0 to disable)
  maxEntries={50}          // Max entries to show
  days={30}                // Fetch last 30 days
  className="custom-class" // Optional styling
/>
```

## Event Types at a Glance

| Event | Icon | Color | Description |
|-------|------|-------|-------------|
| task_created | ➕ | Green | New task created |
| task_updated | ✏️ | Blue | Task modified |
| task_completed | ✅ | Green | Task marked done |
| task_deleted | 🗑️ | Red | Task removed |
| strategist_analysis | 🧠 | Purple | AI analyzed tasks |
| timekeeper_schedule | 📅 | Blue | AI created schedule |
| deadline_reminder | 🔔 | Yellow | Deadline approaching |
| overdue_alert | ⚠️ | Red | Task overdue |

## Common Patterns

### Adding New Event Type

1. **Update types** (`types/activity.ts`):
```typescript
export type EventType =
  | 'task_created'
  | 'your_new_event' // Add here
```

2. **Add icon config** (`components/activity/ActivityEntry.tsx`):
```typescript
const EVENT_CONFIG: Record<EventType, EventConfig> = {
  // ... existing events
  your_new_event: {
    icon: YourIcon,
    color: 'text-color-600',
    bgColor: 'bg-color-100',
    label: 'Your Label'
  }
}
```

3. **Add metadata formatting** (optional):
```typescript
function formatMetadata(entry: ActivityEntryType): string | null {
  // ... existing cases
  if (event_type === 'your_new_event') {
    return `Your custom metadata: ${metadata.someField}`
  }
}
```

### Custom Filtering

```typescript
const response = await getActivityStream({
  event_types: ['task_created', 'task_completed'],
  days: 7,
  limit: 20
})
```

### Manual Refresh Trigger

```tsx
const ActivityStreamWithManualRefresh = () => {
  const refreshRef = useRef<() => void>()

  return (
    <>
      <button onClick={() => refreshRef.current?.()}>
        External Refresh
      </button>
      <ActivityStream ref={refreshRef} />
    </>
  )
}
```

## Timestamp Reference

| Time Difference | Display |
|-----------------|---------|
| < 1 minute | "Just now" |
| 2 minutes | "2 minutes ago" |
| 1 hour | "1 hour ago" |
| Yesterday | "Yesterday at 3:00 PM" |
| This week | "This Week" (in group header) |
| Older | "January 15, 2025" |

## Metadata Fields by Event Type

### Task Events
```typescript
metadata: {
  task_title: string
  priority?: 'low' | 'medium' | 'high'
  due_date?: string // ISO 8601
}
```

### AI Strategist
```typescript
metadata: {
  tasks_analyzed?: number
  confidence_score?: number
  insight_count?: number
}
```

### AI Timekeeper
```typescript
metadata: {
  blocks_scheduled?: number
  tasks_scheduled?: number
  total_study_hours?: number
}
```

### Reminders/Alerts
```typescript
metadata: {
  hours_until_due?: number
  days_overdue?: number
}
```

## Styling Customization

### Override Container
```tsx
<ActivityStream className="custom-height" />
```

```css
.custom-height [class*="h-[400px]"] {
  height: 600px;
}
```

### Theme Colors
Colors automatically adapt to dark mode via Tailwind's `dark:` variants.

## State Management

### Loading States
- `isLoading`: Initial load (shows spinner)
- `isRefreshing`: Background refresh (shows spinning icon on button)
- `error`: Error state (shows error message + retry)

### Empty State
- No entries: Shows "No recent activity" message
- Helpful hint: "Start creating tasks to see your activity here"

## Performance Tips

1. **Limit entries:** Default 50 is optimal for most cases
2. **Adjust refresh interval:** 30s is good balance between freshness and load
3. **Use filters:** Reduce payload by filtering event types
4. **Monitor re-renders:** Components are memoized, but avoid prop changes

## Debugging

### Check API Response
```typescript
import { getActivityStream } from '@/lib/api/activity'

const debug = async () => {
  try {
    const response = await getActivityStream({ days: 7, limit: 10 })
    console.log('Entries:', response.entries)
    console.log('Total:', response.total)
  } catch (error) {
    console.error('API Error:', error)
  }
}
```

### Check Date Grouping
```typescript
import { groupEntriesByDate } from '@/components/activity/ActivityStream'

const groups = groupEntriesByDate(entries)
console.log('Groups:', groups)
```

### Check Event Icon
```typescript
import { EVENT_CONFIG } from '@/components/activity/ActivityEntry'

const config = EVENT_CONFIG['task_created']
console.log('Icon:', config.icon)
console.log('Color:', config.color)
```

## Common Gotchas

1. **Auto-refresh not stopping:**
   - Ensure cleanup in useEffect
   - Check component unmounting properly

2. **Dates not grouping:**
   - Verify `created_at` is ISO 8601 string
   - Check timezone consistency

3. **Click not working:**
   - Ensure `task_id` exists
   - Check event type is not `task_deleted`

4. **Icons not showing:**
   - Verify lucide-react is installed
   - Check icon import in EVENT_CONFIG

## API Endpoints

### Get Activity Stream
```
GET /api/v1/activity?days=30&limit=50
```

**Response:**
```json
{
  "entries": [...],
  "total": 100,
  "page": 1,
  "page_size": 50
}
```

### Get Single Entry
```
GET /api/v1/activity/{id}
```

**Response:**
```json
{
  "id": "...",
  "user_id": "...",
  "event_type": "task_created",
  "description": "...",
  "metadata": {...},
  "created_at": "2024-01-15T10:00:00Z"
}
```

## Testing

### Mock Activity Entry
```typescript
const mockEntry: ActivityEntry = {
  id: 'test-1',
  user_id: 'user-1',
  task_id: 'task-1',
  event_type: 'task_created',
  description: 'Created task: Test Task',
  metadata: {
    task_title: 'Test Task',
    priority: 'high'
  },
  created_at: new Date().toISOString()
}
```

### Test Component
```tsx
import { render, screen } from '@testing-library/react'
import { ActivityEntry } from '@/components/activity/ActivityEntry'

test('renders entry', () => {
  render(<ActivityEntry entry={mockEntry} />)
  expect(screen.getByText('Test Task')).toBeInTheDocument()
})
```

## Accessibility Checklist

- [x] Semantic HTML
- [x] ARIA labels
- [x] Keyboard navigation
- [x] Focus indicators
- [x] Color contrast
- [x] Screen reader support
- [x] Reduced motion (respects user preference)

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Related Documentation

- [Full Implementation Summary](../../../ACTIVITY_STREAM_IMPLEMENTATION_SUMMARY.md)
- [Component README](./README.md)
- [Type Definitions](../../types/activity.ts)
- [API Client](../../lib/api/activity.ts)

## Support

For issues or questions:
1. Check console for errors
2. Verify API is running and accessible
3. Check TypeScript types match API response
4. Review test files for usage examples

## Version History

- **v1.0.0** (2025-12-16): Initial implementation
  - Activity stream with date grouping
  - Auto-refresh (30s)
  - 8 event types
  - Full accessibility
  - Comprehensive tests
