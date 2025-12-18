---
id: 0005
title: create nextjs app router skill document
stage: general
date: 2025-12-15
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: 001-studyflow-ai-companion
user: user
command: none
labels: ["skill-document", "nextjs", "app-router", "react", "frontend", "documentation"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/nextjs-app-router.md
tests:
  - none
---

## Prompt

Create a comprehensive skill document for building modern web applications using Next.js 14+ with the App Router architecture.

The skill should cover:

**App Router Fundamentals:**
- File-based routing structure (app directory)
- Page, layout, loading, error, and not-found components
- Route groups and parallel routes
- Dynamic routes with params and searchParams
- Nested layouts and template components
- Route handlers (API routes in app directory)

**Server vs Client Components:**
- When to use Server Components (default) vs Client Components
- 'use client' and 'use server' directives
- Data fetching in Server Components
- Event handlers and hooks require Client Components
- Composing Server and Client Components correctly

**Data Fetching:**
- Server-side data fetching with async/await
- fetch with caching strategies (force-cache, no-store, revalidate)
- Parallel and sequential data fetching
- Streaming with Suspense boundaries
- Loading states and error handling
- Server Actions for mutations

**Routing & Navigation:**
- Link component for client-side navigation
- useRouter, usePathname, useSearchParams hooks
- Programmatic navigation
- Route prefetching
- Query parameters and dynamic segments

**Styling:**
- CSS Modules
- Tailwind CSS integration
- Global styles and fonts
- Responsive design patterns

**State Management:**
- Client-side state with useState, useReducer
- Server state vs Client state separation
- Context API for Client Components
- URL state with searchParams

**Forms & Mutations:**
- Server Actions for form submissions
- Form validation with Zod
- Optimistic updates
- Loading and error states
- Progressive enhancement

**API Integration:**
- Calling external APIs from Server Components
- Route handlers for custom API endpoints
- Authentication with middleware
- CORS and API security

**Common Patterns:**
- Authentication flow (login, register, protected routes)
- Dashboard layouts with nested navigation
- Data tables with filtering and pagination
- Forms with client and server validation
- Modal dialogs and dynamic UI
- Toast notifications

**Performance Optimization:**
- Image optimization with next/image
- Font optimization
- Code splitting and lazy loading
- Static vs Dynamic rendering
- Incremental Static Regeneration (ISR)

Provide complete, working examples for each pattern with proper TypeScript types. Include common mistakes and best practices.

Target audience: Frontend developers building React applications with Next.js App Router.

## Response snapshot

Created comprehensive Next.js 14+ App Router skill document at `.claude/skills/nextjs-app-router.md` (approximately 1,400 lines).

The document includes:

**Structure (14 major sections):**
1. Introduction to App Router - what it is, installation, basic setup, comparison with Pages Router
2. App Router Fundamentals - file-based routing, special files (page, layout, loading, error, not-found), dynamic routes, route groups, parallel routes, route handlers
3. Server vs Client Components - understanding differences, when to use each, composing correctly, Server Actions
4. Data Fetching - async/await in Server Components, caching strategies, parallel/sequential fetching, Suspense streaming, error handling, request deduplication
5. Routing & Navigation - Link component, useRouter/usePathname/useSearchParams hooks, programmatic navigation, prefetching, searchParams
6. Styling - CSS Modules, Tailwind CSS, global styles, font optimization, responsive design
7. State Management - client-side state (useState, useReducer), Context API, URL state, server vs client state separation
8. Forms & Mutations - Server Actions, progressive enhancement, Zod validation, optimistic updates, useFormState/useFormStatus
9. API Integration - external API calls, Route handlers, middleware for auth, CORS configuration
10. Performance Optimization - Image/font optimization, code splitting, lazy loading, static vs dynamic rendering, ISR, route segment config, metadata/SEO
11. Common Patterns - authentication flow, dashboard layouts, data tables with filtering/pagination, modal dialogs, toast notifications
12. Common Pitfalls to Avoid - 7 major pitfalls with ❌/✅ examples (client hooks in server components, not awaiting async, incorrect image config, etc.)
13. Decision Trees - visual guides for Server vs Client Components, caching strategies, form handling
14. Complete Examples - blog with authentication and comments, e-commerce product catalog with filters

**Key Features:**
- Professional formatting matching existing skill documents
- Clear ✅/❌ pattern examples throughout
- Complete working code examples with TypeScript types
- Decision trees for architectural choices
- Two comprehensive real-world examples (blog, e-commerce)
- Performance optimization guidelines with checklists
- SEO and metadata best practices
- Progressive enhancement patterns
- Streaming and Suspense examples

**Coverage:**
- 60+ code examples with full context and TypeScript types
- All routing patterns (static, dynamic, catch-all, parallel, route groups)
- Server Component vs Client Component composition patterns
- Data fetching strategies (static, dynamic, ISR, streaming)
- Form handling with Server Actions and validation
- Authentication and middleware patterns
- Image and font optimization with next/image and next/font
- State management approaches (client, server, URL state)
- API integration patterns (external APIs, Route handlers)
- Common UI patterns (dashboards, tables, modals, toasts)

## Outcome

- ✅ Impact: Created production-ready reference documentation for Next.js 14+ App Router that frontend developers can use for all common patterns and architectural decisions
- 🧪 Tests: No automated tests (documentation artifact)
- 📁 Files: Created 1 new skill document (1400+ lines)
- 🔁 Next prompts: Could create complementary skills for Next.js authentication (NextAuth.js), advanced data fetching patterns, or Next.js deployment strategies
- 🧠 Reflection: Document comprehensively covers Next.js App Router from fundamentals to advanced patterns, with clear examples showing the paradigm shift from Pages Router to App Router (Server Components first)

## Evaluation notes (flywheel)

- Failure modes observed: None - document created successfully on first attempt
- Graders run and results (PASS/FAIL): Manual review - PASS (comprehensive coverage, clear Server vs Client distinction, practical examples with TypeScript)
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Could add more advanced topics like middleware patterns, Edge Runtime specifics, or Partial Prerendering if needed
