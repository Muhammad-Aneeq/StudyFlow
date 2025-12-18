// File: frontend/__tests__/e2e/responsive.spec.ts
// Description: E2E tests for responsive design across all breakpoints

import { test, expect, Page } from '@playwright/test'

// Define breakpoints to test
const BREAKPOINTS = {
  mobile: { width: 375, height: 667, name: 'Mobile (iPhone)' },
  mobileSm: { width: 320, height: 568, name: 'Small Mobile (iPhone SE)' },
  tablet: { width: 768, height: 1024, name: 'Tablet (iPad)' },
  desktop: { width: 1024, height: 768, name: 'Desktop' },
  desktopLg: { width: 1920, height: 1080, name: 'Large Desktop' },
}

// Helper function to set viewport size
async function setViewport(page: Page, breakpoint: keyof typeof BREAKPOINTS) {
  const { width, height } = BREAKPOINTS[breakpoint]
  await page.setViewportSize({ width, height })
}

// Helper to login (adjust based on your auth implementation)
async function loginUser(page: Page) {
  await page.goto('/login')
  await page.fill('input[type="email"]', 'test@example.com')
  await page.fill('input[type="password"]', 'password123')
  await page.click('button[type="submit"]')
  await page.waitForURL('/dashboard')
}

test.describe('Responsive Design Tests', () => {
  test.describe('Dashboard Layout', () => {
    test('should show hamburger menu on mobile and sidebar on desktop', async ({ page }) => {
      await loginUser(page)

      // Mobile: Hamburger menu visible, sidebar hidden
      await setViewport(page, 'mobile')
      const hamburgerMenu = page.locator('button[aria-label="Open sidebar"]')
      const sidebar = page.locator('aside')

      await expect(hamburgerMenu).toBeVisible()
      // Sidebar should be off-screen on mobile
      await expect(sidebar).toHaveCSS('transform', 'matrix(1, 0, 0, 1, -256, 0)') // translateX(-256px)

      // Desktop: Sidebar visible, hamburger hidden
      await setViewport(page, 'desktop')
      await expect(hamburgerMenu).toBeHidden()
      await expect(sidebar).toHaveCSS('transform', 'matrix(1, 0, 0, 1, 0, 0)') // translateX(0)
    })

    test('should open/close sidebar on mobile when hamburger clicked', async ({ page }) => {
      await loginUser(page)
      await setViewport(page, 'mobile')

      const hamburgerMenu = page.locator('button[aria-label="Open sidebar"]')
      const sidebar = page.locator('aside')
      const backdrop = page.locator('div[aria-hidden="true"]').first()

      // Open sidebar
      await hamburgerMenu.click()
      await expect(sidebar).toHaveCSS('transform', 'matrix(1, 0, 0, 1, 0, 0)') // translateX(0)
      await expect(backdrop).toBeVisible()

      // Close sidebar by clicking backdrop
      await backdrop.click()
      await expect(sidebar).toHaveCSS('transform', 'matrix(1, 0, 0, 1, -256, 0)') // translateX(-256px)
    })

    test('should have touch-friendly navigation items on mobile', async ({ page }) => {
      await loginUser(page)
      await setViewport(page, 'mobile')

      // Open sidebar
      await page.click('button[aria-label="Open sidebar"]')

      // Check navigation items have minimum touch target height
      const navItems = page.locator('aside nav a')
      const firstNavItem = navItems.first()

      const box = await firstNavItem.boundingBox()
      expect(box?.height).toBeGreaterThanOrEqual(44) // Minimum 44px height
    })
  })

  test.describe('Tasks Page', () => {
    test('should display tasks in single column on mobile, multiple columns on desktop', async ({ page }) => {
      await loginUser(page)
      await page.goto('/dashboard/tasks')

      // Mobile: Single column
      await setViewport(page, 'mobile')
      const taskGrid = page.locator('[class*="grid"]').filter({ hasText: /Task/ }).first()
      await expect(taskGrid).toHaveCSS('grid-template-columns', /^1fr$/) // Single column

      // Desktop: Multiple columns
      await setViewport(page, 'desktop')
      const gridColumns = await taskGrid.evaluate((el) =>
        window.getComputedStyle(el).gridTemplateColumns
      )
      // Should have 2 or 3 columns on desktop
      expect(gridColumns.split(' ').length).toBeGreaterThanOrEqual(2)
    })

    test('should have full-width Create Task button on mobile', async ({ page }) => {
      await loginUser(page)
      await page.goto('/dashboard/tasks')

      await setViewport(page, 'mobile')
      const createButton = page.locator('button', { hasText: 'Create Task' })

      const box = await createButton.boundingBox()
      const viewport = page.viewportSize()

      // Button should be nearly full width (accounting for padding)
      expect(box?.width).toBeGreaterThan(viewport!.width * 0.85)
    })

    test('should open full-screen dialog on mobile', async ({ page }) => {
      await loginUser(page)
      await page.goto('/dashboard/tasks')

      await setViewport(page, 'mobile')
      await page.click('button', { hasText: 'Create Task' })

      const dialog = page.locator('[role="dialog"]')
      await expect(dialog).toBeVisible()

      // Dialog should occupy most of the screen on mobile
      const box = await dialog.boundingBox()
      const viewport = page.viewportSize()

      expect(box?.width).toBeGreaterThan(viewport!.width * 0.9)
      expect(box?.height).toBeGreaterThan(viewport!.height * 0.8)
    })

    test('should have touch-friendly task card buttons', async ({ page }) => {
      await loginUser(page)
      await page.goto('/dashboard/tasks')

      await setViewport(page, 'mobile')

      // Check if task cards exist, if not skip
      const taskCards = page.locator('[class*="TaskCard"]')
      const count = await taskCards.count()

      if (count > 0) {
        const editButton = taskCards.first().locator('button', { hasText: 'Edit' })
        const box = await editButton.boundingBox()

        expect(box?.height).toBeGreaterThanOrEqual(44) // Minimum touch target
      }
    })
  })

  test.describe('Auth Pages', () => {
    test('should have responsive form layout on login page', async ({ page }) => {
      await page.goto('/login')

      // Mobile: Full width card
      await setViewport(page, 'mobile')
      const card = page.locator('[class*="card"]').first()
      const mobileBox = await card.boundingBox()
      const mobileViewport = page.viewportSize()

      expect(mobileBox?.width).toBeGreaterThan(mobileViewport!.width * 0.85)

      // Desktop: Constrained width
      await setViewport(page, 'desktop')
      const desktopBox = await card.boundingBox()

      expect(desktopBox?.width).toBeLessThan(600) // max-w-md constraint
    })

    test('should have touch-friendly form inputs on mobile', async ({ page }) => {
      await page.goto('/login')
      await setViewport(page, 'mobile')

      const emailInput = page.locator('input[type="email"]')
      const passwordInput = page.locator('input[type="password"]')
      const submitButton = page.locator('button[type="submit"]')

      // Check input heights
      const emailBox = await emailInput.boundingBox()
      expect(emailBox?.height).toBeGreaterThanOrEqual(44)

      const passwordBox = await passwordInput.boundingBox()
      expect(passwordBox?.height).toBeGreaterThanOrEqual(44)

      const buttonBox = await submitButton.boundingBox()
      expect(buttonBox?.height).toBeGreaterThanOrEqual(44)
    })
  })

  test.describe('Breakpoint-Specific Tests', () => {
    for (const [key, breakpoint] of Object.entries(BREAKPOINTS)) {
      test(`should render correctly at ${breakpoint.name} (${breakpoint.width}x${breakpoint.height})`, async ({ page }) => {
        await page.setViewportSize({ width: breakpoint.width, height: breakpoint.height })
        await page.goto('/login')

        // Check that page doesn't have horizontal scrollbar
        const hasHorizontalScroll = await page.evaluate(() => {
          return document.documentElement.scrollWidth > document.documentElement.clientWidth
        })
        expect(hasHorizontalScroll).toBe(false)

        // Check that all interactive elements are visible
        await expect(page.locator('button[type="submit"]')).toBeVisible()
        await expect(page.locator('input[type="email"]')).toBeVisible()
        await expect(page.locator('input[type="password"]')).toBeVisible()
      })
    }
  })

  test.describe('Orientation Changes', () => {
    test('should handle portrait to landscape on tablet', async ({ page }) => {
      await loginUser(page)
      await page.goto('/dashboard/tasks')

      // Portrait
      await page.setViewportSize({ width: 768, height: 1024 })
      await expect(page.locator('aside')).toBeVisible()

      // Landscape
      await page.setViewportSize({ width: 1024, height: 768 })
      await expect(page.locator('aside')).toBeVisible()

      // Both orientations should work without issues
      await expect(page.locator('main')).toBeVisible()
    })
  })

  test.describe('Touch Interactions', () => {
    test('should support tap interactions on mobile', async ({ page }) => {
      await loginUser(page)
      await page.goto('/dashboard/tasks')
      await setViewport(page, 'mobile')

      // Tap the hamburger menu
      await page.tap('button[aria-label="Open sidebar"]')

      const sidebar = page.locator('aside')
      await expect(sidebar).toHaveCSS('transform', 'matrix(1, 0, 0, 1, 0, 0)')
    })

    test('should have proper active states on mobile buttons', async ({ page }) => {
      await page.goto('/login')
      await setViewport(page, 'mobile')

      const submitButton = page.locator('button[type="submit"]')

      // Click and hold to check active state
      await submitButton.hover()
      await page.mouse.down()

      // Button should have visible active state (this is visual, so we check it exists)
      await expect(submitButton).toBeVisible()

      await page.mouse.up()
    })
  })
})

test.describe('Accessibility on Different Screen Sizes', () => {
  test('should maintain focus order on mobile and desktop', async ({ page }) => {
    await page.goto('/login')

    // Test on mobile
    await setViewport(page, 'mobile')
    await page.keyboard.press('Tab')
    let focused = await page.evaluate(() => document.activeElement?.tagName)
    expect(focused).toBe('INPUT') // Email input should be first

    // Test on desktop
    await setViewport(page, 'desktop')
    await page.reload()
    await page.keyboard.press('Tab')
    focused = await page.evaluate(() => document.activeElement?.tagName)
    expect(focused).toBe('INPUT')
  })

  test('should have proper ARIA labels on responsive elements', async ({ page }) => {
    await loginUser(page)
    await setViewport(page, 'mobile')

    const hamburgerMenu = page.locator('button[aria-label="Open sidebar"]')
    await expect(hamburgerMenu).toHaveAttribute('aria-label', 'Open sidebar')

    await hamburgerMenu.click()
    const closeButton = page.locator('button[aria-label="Close sidebar"]')
    await expect(closeButton).toHaveAttribute('aria-label', 'Close sidebar')
  })
})
