# Responsive Design Testing Checklist

## Overview
This document provides a comprehensive checklist for testing responsive design across all breakpoints in the StudyFlow application.

## Breakpoints
The application uses the following breakpoints:
- **320px** - Small Mobile (iPhone SE)
- **375px** - Mobile (iPhone 12)
- **640px** - Large Mobile / Small Tablet
- **768px** - Tablet (iPad)
- **1024px** - Desktop
- **1280px** - Large Desktop
- **1536px** - Extra Large Desktop

## Testing Devices
### Real Devices (Recommended)
- iPhone SE (320x568)
- iPhone 12/13 (375x667)
- iPad (768x1024)
- iPad Pro (1024x1366)
- Desktop (1920x1080)

### Browser DevTools
- Chrome DevTools Device Mode
- Firefox Responsive Design Mode
- Safari Responsive Design Mode

## General Testing Checklist

### Layout & Structure
- [ ] No horizontal scrolling at any breakpoint
- [ ] All content is visible and accessible
- [ ] Appropriate margins and padding at each breakpoint
- [ ] Grid layouts adapt correctly (1 column mobile → 2-3 columns desktop)
- [ ] Page header scales appropriately
- [ ] Footer remains at bottom or end of content

### Touch Targets (Mobile)
- [ ] All interactive elements are minimum 44x44px
- [ ] Adequate spacing between touch targets (8px minimum)
- [ ] Links and buttons are easy to tap without accidental clicks
- [ ] Form inputs are large enough for comfortable typing
- [ ] Checkbox and radio buttons are touch-friendly

### Typography
- [ ] Text remains readable at all sizes (minimum 16px body text on mobile)
- [ ] Headings scale appropriately
- [ ] Line length doesn't exceed 75 characters on large screens
- [ ] No text truncation unless intended (with ellipsis)
- [ ] Proper contrast ratios maintained

### Navigation
- [ ] Mobile menu accessible via hamburger icon
- [ ] Desktop sidebar visible and functional
- [ ] Navigation items have proper active states
- [ ] Smooth transitions between menu states
- [ ] Keyboard navigation works on all devices

### Images & Media
- [ ] Images scale proportionally
- [ ] No image distortion or stretching
- [ ] Proper lazy loading on mobile
- [ ] Icons remain visible and properly sized

## Component-Specific Testing

### Dashboard Layout (`app/(dashboard)/layout.tsx`)
#### Mobile (< 1024px)
- [ ] Hamburger menu visible in top bar
- [ ] Sidebar hidden by default
- [ ] Sidebar slides in from left when hamburger clicked
- [ ] Backdrop overlay appears when sidebar open
- [ ] Clicking backdrop closes sidebar
- [ ] Page content doesn't shift when sidebar opens
- [ ] Scrolling disabled on body when sidebar open

#### Desktop (≥ 1024px)
- [ ] Sidebar permanently visible
- [ ] No hamburger menu
- [ ] Main content has proper left padding (pl-64)
- [ ] Navigation items have hover states

#### Touch Interactions
- [ ] Navigation links are 44px minimum height on mobile
- [ ] Smooth slide animation for sidebar
- [ ] No janky scrolling or layout shifts

### Task Card (`components/tasks/TaskCard.tsx`)
#### Mobile (< 768px)
- [ ] Single column layout
- [ ] Full card width minus padding
- [ ] Larger checkbox (20x20px minimum)
- [ ] Touch-friendly Edit button (44px height)
- [ ] Touch-friendly Delete button (44x44px)
- [ ] Course badge truncates properly
- [ ] Description shows 2 lines with ellipsis

#### Desktop (≥ 768px)
- [ ] Cards in 2-3 column grid
- [ ] Standard checkbox size (16x16px)
- [ ] Standard button sizing
- [ ] Description shows 3 lines
- [ ] Hover effects on buttons

#### Swipeable Task Card (Optional)
- [ ] Swipe right (100px) to complete task
- [ ] Swipe left (100px) to delete task
- [ ] Visual feedback during swipe (background color change)
- [ ] Smooth animation on swipe completion
- [ ] Card returns to position if swipe < 100px

### Task Dialog (`components/tasks/TaskDialog.tsx`)
#### Mobile (< 768px)
- [ ] Full screen modal (or near full-screen)
- [ ] Slides up from bottom
- [ ] Close button in top right (44x44px)
- [ ] Form inputs full width
- [ ] Large input heights (44px)
- [ ] Date picker optimized for touch
- [ ] Submit button full width and 44px height

#### Desktop (≥ 768px)
- [ ] Centered modal with max-width
- [ ] Zoom-in animation
- [ ] Two-column form layout where appropriate
- [ ] Standard input sizes
- [ ] Standard button sizes

### Tasks Page (`app/(dashboard)/tasks/page.tsx`)
#### Mobile
- [ ] Page title scales down
- [ ] Create Task button full width
- [ ] Stats cards in 3-column grid (smaller text)
- [ ] Task grid: 1 column
- [ ] Filters stack vertically (if present)

#### Tablet
- [ ] 2-column task grid
- [ ] Stats cards remain 3 columns

#### Desktop
- [ ] 3-column task grid
- [ ] Create Task button auto width
- [ ] Inline filters (if present)

### Auth Pages (`app/(auth)/login/page.tsx`, `register/page.tsx`)
#### Mobile
- [ ] Card full width with padding
- [ ] Larger title text (text-xl)
- [ ] Input height: 44px
- [ ] Labels: 14px
- [ ] Submit button: 44px height, full width
- [ ] "Forgot password" link has touch-friendly spacing

#### Desktop
- [ ] Card constrained to max-w-md
- [ ] Centered on page
- [ ] Standard input sizes (40px)
- [ ] Standard button sizes

## Interaction Testing

### Touch Gestures (Mobile)
- [ ] Tap interactions work correctly
- [ ] Long press doesn't trigger unintended actions
- [ ] Swipe gestures on task cards work smoothly
- [ ] Pull-to-refresh disabled where not needed
- [ ] Pinch-to-zoom allowed (viewport allows zoom up to 5x)

### Keyboard Navigation
- [ ] Tab order logical on all screen sizes
- [ ] Focus visible on all interactive elements
- [ ] Enter/Space activate buttons and links
- [ ] Escape closes modals and dropdowns

### Mouse/Trackpad (Desktop)
- [ ] Hover states on interactive elements
- [ ] Cursor changes to pointer on clickable items
- [ ] Click interactions work
- [ ] Scroll behavior smooth

## Orientation Testing

### Portrait Mode
- [ ] Mobile: All features accessible
- [ ] Tablet: Sidebar behavior correct
- [ ] Content stacks vertically

### Landscape Mode
- [ ] Mobile: Sidebar behavior adjusts
- [ ] Tablet: More content visible horizontally
- [ ] Desktop: No changes needed

## Performance Testing

### Mobile Networks
- [ ] Page loads quickly on 3G
- [ ] Images load progressively
- [ ] Critical CSS inlined
- [ ] No layout shifts during load

### Animations
- [ ] Sidebar slide animation smooth (60fps)
- [ ] Dialog transitions smooth
- [ ] No janky scrolling
- [ ] Reduced motion respected (prefers-reduced-motion)

## Accessibility Testing

### Screen Readers
- [ ] Mobile menu announces state (open/closed)
- [ ] Task completion announced
- [ ] Form errors announced
- [ ] Proper heading hierarchy

### Visual
- [ ] Text contrast meets WCAG AA (4.5:1)
- [ ] Focus indicators visible
- [ ] Color not sole indicator
- [ ] Text resizable up to 200%

### Motor
- [ ] Touch targets 44x44px minimum
- [ ] No time-based actions
- [ ] Click/tap areas don't overlap
- [ ] Keyboard only navigation possible

## Browser Testing

### Chrome/Edge (Chromium)
- [ ] All breakpoints render correctly
- [ ] Animations smooth
- [ ] Touch events work

### Firefox
- [ ] Layout consistent with Chrome
- [ ] No rendering bugs
- [ ] Performance acceptable

### Safari (iOS/macOS)
- [ ] Touch gestures work
- [ ] Webkit-specific CSS works
- [ ] No iOS quirks (bottom nav bar)

## Automated Testing

### E2E Tests (Playwright)
Run: `npm run test:e2e -- responsive.spec.ts`

- [ ] Dashboard layout tests pass
- [ ] Task page tests pass
- [ ] Auth page tests pass
- [ ] All breakpoint tests pass
- [ ] Touch interaction tests pass

### Visual Regression
Run: `npm run test:visual`

- [ ] No unexpected layout changes
- [ ] Screenshots match baseline at all breakpoints

## Known Issues & Workarounds

### iOS Safari
- **Issue**: Bottom navigation bar covers content
- **Fix**: Add safe-area-inset-bottom padding

### Android Chrome
- **Issue**: Viewport height includes address bar
- **Fix**: Use `100dvh` instead of `100vh` where appropriate

### Small Screens (< 320px)
- **Issue**: Some content may overflow
- **Status**: Not supported (minimum 320px)

## Testing Workflow

1. **Local Testing**
   ```bash
   npm run dev
   # Open http://localhost:3000
   # Use browser DevTools responsive mode
   ```

2. **Manual Device Testing**
   - Connect device to same network
   - Access app via local IP
   - Test all features on real device

3. **Automated Testing**
   ```bash
   npm run test:e2e -- responsive.spec.ts
   ```

4. **Visual Regression**
   ```bash
   npm run test:visual
   ```

## Sign-off Checklist

Before marking responsive design as complete:
- [ ] All manual tests pass on 3+ real devices
- [ ] All automated E2E tests pass
- [ ] Visual regression tests pass
- [ ] No critical accessibility issues
- [ ] Performance acceptable on 3G
- [ ] Cross-browser tested (Chrome, Firefox, Safari)
- [ ] Stakeholder approval obtained

## Resources

- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- [Mobile Touch Target Sizes](https://www.w3.org/WAI/WCAG21/Understanding/target-size.html)
- [Responsive Design Checklist](https://responsivedesignchecklist.com/)
- [Can I Use](https://caniuse.com/) - Browser compatibility

## Reporting Issues

When reporting responsive design issues:
1. Device/browser (e.g., iPhone 12, Chrome 120)
2. Viewport size (e.g., 375x667)
3. Orientation (portrait/landscape)
4. Screenshot or video
5. Steps to reproduce
6. Expected vs actual behavior
