// File: frontend/app/page.tsx
// Description: Public landing page with hero section and authentication CTAs

import Link from 'next/link'

export default function LandingPage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-primary/10 to-background p-4">
      <div className="container mx-auto max-w-4xl text-center">
        {/* Hero Section */}
        <div className="space-y-6">
          <h1 className="text-5xl font-bold tracking-tight text-foreground sm:text-6xl md:text-7xl">
            StudyFlow
          </h1>
          <p className="text-xl text-muted-foreground sm:text-2xl">
            AI-Powered Student Productivity Platform
          </p>
          <p className="mx-auto max-w-2xl text-lg text-muted-foreground">
            Intelligent task management, priority recommendations, and schedule optimization powered by six specialized AI agents designed to help you succeed.
          </p>
        </div>

        {/* CTA Buttons */}
        <div className="mt-12 flex flex-col items-center justify-center gap-4 sm:flex-row">
          <Link
            href="/register"
            className="inline-flex h-12 items-center justify-center rounded-md bg-primary px-8 text-base font-medium text-primary-foreground shadow transition-colors hover:bg-primary/90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50"
          >
            Get Started
          </Link>
          <Link
            href="/login"
            className="inline-flex h-12 items-center justify-center rounded-md border border-input bg-background px-8 text-base font-medium shadow-sm transition-colors hover:bg-accent hover:text-accent-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50"
          >
            Sign In
          </Link>
        </div>

        {/* Features */}
        <div className="mt-20 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          <div className="rounded-lg border bg-card p-6 shadow-sm">
            <h3 className="mb-2 text-lg font-semibold">Task Management</h3>
            <p className="text-sm text-muted-foreground">
              Organize your coursework with intelligent task tracking and priority management
            </p>
          </div>
          <div className="rounded-lg border bg-card p-6 shadow-sm">
            <h3 className="mb-2 text-lg font-semibold">AI Strategist</h3>
            <p className="text-sm text-muted-foreground">
              Get priority recommendations based on urgency, importance, and workload
            </p>
          </div>
          <div className="rounded-lg border bg-card p-6 shadow-sm">
            <h3 className="mb-2 text-lg font-semibold">Schedule Optimizer</h3>
            <p className="text-sm text-muted-foreground">
              Automatic schedule generation with balanced workload distribution
            </p>
          </div>
        </div>
      </div>
    </main>
  )
}
