# Activity Stream Components

## Component Hierarchy

```
ActivityStream (Container)
├── CardHeader
│   ├── Title & Description
│   ├── Live Badge (if auto-refresh enabled)
│   ├── Refresh Button
│   └── Expand/Collapse Button
└── CardContent
    └── ScrollArea (h-400px)
        └── Date Groups
            ├── "Today" Section
            │   ├── ActivityEntry 1
            │   ├── ActivityEntry 2
            │   └── ...
            ├── "Yesterday" Section
            │   └── ActivityEntry N
            ├── "This Week" Section
            └── "Last Week" Section
```

## Component Architecture

### ActivityStream (Main Container)
- **Type:** Client Component (`'use client'`)
- **Purpose:** Manages activity data, auto-refresh, date grouping
- **State:**
  - `entries`: Array of activity entries
  - `isLoading`: Initial load state
  - `isRefreshing`: Background refresh state
  - `error`: Error message
  - `lastFetchTime`: Last successful fetch timestamp
  - `isExpanded`: Expand/collapse state

- **Effects:**
  - Initial fetch on mount
  - Auto-refresh polling (30s interval)
  - Cleanup on unmount

- **Props:**
  - `refreshInterval?: number` (default: 30000ms)
  - `maxEntries?: number` (default: 50)
  - `days?: number` (default: 30)
  - `className?: string`

### ActivityEntry (Individual Entry)
- **Type:** Client Component (`'use client'`)
- **Purpose:** Display single activity entry with icon, description, timestamp
- **Features:**
  - Event-specific icon and color
  - Smart timestamp formatting
  - Metadata display
  - Click navigation (if applicable)
  - Keyboard accessibility
  - Tooltip with details

- **Props:**
  - `entry: ActivityEntryType` (required)
  - `className?: string`

## Data Flow

```
Dashboard Page
    ↓ (renders)
ActivityStream
    ↓ (useEffect)
API Client (getActivityStream)
    ↓ (HTTP GET)
Backend API (/api/v1/activity)
    ↓ (response)
API Client
    ↓ (setEntries)
ActivityStream State
    ↓ (useMemo)
Date Grouping Logic
    ↓ (map)
ActivityEntry Components
    ↓ (onClick)
Next.js Router (navigate to task)
```

## Event Type Configuration

```typescript
const EVENT_CONFIG = {
  task_created: {
    icon: Plus,
    color: 'text-green-600',
    bgColor: 'bg-green-100',
    label: 'Created'
  },
  task_updated: {
    icon: Edit,
    color: 'text-blue-600',
    bgColor: 'bg-blue-100',
    label: 'Updated'
  },
  // ... other events
}
```

## Date Grouping Algorithm

```typescript
function getDateLabel(date: Date): DateGroupLabel {
  const today = startOfDay(new Date())
  const entryDate = startOfDay(date)

  if (isSameDay(entryDate, today)) return 'Today'
  if (isSameDay(entryDate, subDays(today, 1))) return 'Yesterday'
  if (isThisWeek(entryDate)) return 'This Week'
  if (isLastWeek(entryDate)) return 'Last Week'
  return format(entryDate, 'MMMM d, yyyy')
}
```

## Auto-Refresh Mechanism

```typescript
useEffect(() => {
  if (refreshInterval <= 0) return

  const interval = setInterval(() => {
    fetchActivityStream(false) // Don't show loading spinner
  }, refreshInterval)

  return () => clearInterval(interval) // Cleanup
}, [refreshInterval, fetchActivityStream])
```

## Timestamp Formatting

```typescript
function formatTimestamp(dateString: string): string {
  const diffInMinutes = (now - date) / 60000

  if (diffInMinutes < 1) return 'Just now'
  if (diffInMinutes < 1440) return formatDistanceToNow(date)
  if (isYesterday(date)) return `Yesterday at ${format(date, 'h:mm a')}`
  return format(date, 'MMM d, yyyy')
}
```

## Usage Example

```tsx
import { ActivityStream } from '@/components/activity'

export default function DashboardPage() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
      <div className="lg:col-span-1">
        <ActivityStream
          refreshInterval={30000}  // 30 seconds
          maxEntries={50}          // Show up to 50 entries
          days={30}                // Fetch last 30 days
        />
      </div>
    </div>
  )
}
```

## API Integration

### Fetching Activity Stream

```typescript
import { getActivityStream } from '@/lib/api/activity'

const response = await getActivityStream({
  days: 30,
  limit: 50,
  offset: 0,
  event_types: ['task_created', 'task_completed'] // Optional filter
})

// Response structure:
// {
//   entries: ActivityEntry[],
//   total: number,
//   page: number,
//   page_size: number
// }
```

### Activity Entry Structure

```typescript
interface ActivityEntry {
  id: string
  user_id: string
  task_id?: string | null
  event_type: EventType
  description: string
  metadata: ActivityEntryMetadata
  created_at: string // ISO 8601
}
```

## Styling

### Tailwind Classes Used
- **Layout:** `grid`, `grid-cols-*`, `gap-*`, `space-y-*`
- **Sizing:** `h-[400px]`, `w-*`, `max-w-*`
- **Colors:** Event-specific colors (green, blue, red, purple, yellow)
- **Effects:** `hover:bg-muted/50`, `animate-spin`, `animate-pulse`
- **Typography:** `text-sm`, `text-xs`, `font-semibold`, `leading-*`
- **Spacing:** `p-*`, `px-*`, `py-*`, `mt-*`, `mb-*`

### Responsive Breakpoints
- **Mobile:** Default (full-width)
- **Desktop (lg):** `lg:col-span-*`, `lg:grid-cols-*`

## Performance Considerations

1. **React.memo:** Both components wrapped to prevent unnecessary re-renders
2. **useMemo:** Date grouping memoized
3. **useCallback:** API fetch function memoized
4. **Cleanup:** Interval cleared on unmount
5. **Scroll Optimization:** Fixed height with ScrollArea

## Accessibility

- Semantic HTML (headings, buttons, lists)
- ARIA labels for icon buttons
- Keyboard navigation (Tab, Enter, Space)
- Screen reader support
- Color + icon (not color alone)
- Sufficient contrast ratios

## Testing

### Unit Tests Location
- `frontend/__tests__/unit/components/activity/ActivityStream.test.tsx`
- `frontend/__tests__/unit/components/activity/ActivityEntry.test.tsx`

### Test Coverage
- Component rendering
- User interactions
- State management
- Auto-refresh
- Date grouping
- Error handling
- Accessibility

## Common Issues & Solutions

### Issue: Auto-refresh not working
**Solution:** Check that `refreshInterval > 0` and component is mounted

### Issue: Entries not grouping correctly
**Solution:** Verify `created_at` is valid ISO 8601 string

### Issue: Click navigation not working
**Solution:** Ensure entry has `task_id` and event type is not `task_deleted`

### Issue: Timestamp shows wrong time
**Solution:** Check system timezone and date-fns configuration

## Future Enhancements

- [ ] Infinite scroll / pagination
- [ ] Event type filter UI
- [ ] Search functionality
- [ ] WebSocket real-time updates
- [ ] Virtualized scrolling for large lists
- [ ] User preferences (refresh interval, visible events)
- [ ] Export activity log
- [ ] Activity analytics

## Dependencies

```json
{
  "date-fns": "^3.0.0",
  "lucide-react": "^0.300.0",
  "next": "^14.0.0",
  "react": "^18.0.0"
}
```

## Related Files

- **Types:** `frontend/types/activity.ts`
- **API:** `frontend/lib/api/activity.ts`
- **Dashboard:** `frontend/app/(dashboard)/page.tsx`
- **Tests:** `frontend/__tests__/unit/components/activity/`
- **Documentation:** `ACTIVITY_STREAM_IMPLEMENTATION_SUMMARY.md`
