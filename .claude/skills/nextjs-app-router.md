# Next.js 14+ App Router Guide

A comprehensive reference for building modern web applications using Next.js 14+ with the App Router architecture, covering Server Components, data fetching, routing patterns, and performance optimization.

---

## Table of Contents

1. [Introduction to App Router](#introduction-to-app-router)
2. [App Router Fundamentals](#app-router-fundamentals)
3. [Server vs Client Components](#server-vs-client-components)
4. [Data Fetching](#data-fetching)
5. [Routing & Navigation](#routing--navigation)
6. [Styling](#styling)
7. [State Management](#state-management)
8. [Forms & Mutations](#forms--mutations)
9. [API Integration](#api-integration)
10. [Performance Optimization](#performance-optimization)
11. [Common Patterns](#common-patterns)
12. [Common Pitfalls to Avoid](#common-pitfalls-to-avoid)
13. [Decision Trees](#decision-trees)
14. [Complete Examples](#complete-examples)

---

## Introduction to App Router

### What is App Router?

The App Router is Next.js's modern routing system introduced in version 13+ and stabilized in 14+. It introduces:

- **React Server Components** - Components that render on the server by default
- **File-based routing** - Folder structure defines routes
- **Nested layouts** - Shared UI across routes
- **Streaming** - Progressive UI rendering
- **Server Actions** - Server-side mutations

**Key Differences from Pages Router:**

| Feature | App Router (`app/`) | Pages Router (`pages/`) |
|---------|---------------------|-------------------------|
| Default Components | Server Components | Client Components |
| Data Fetching | async/await in components | getServerSideProps, getStaticProps |
| Layouts | Nested layouts with `layout.tsx` | `_app.tsx` only |
| Loading States | `loading.tsx` per route | Manual implementation |
| Error Handling | `error.tsx` per route | `_error.tsx` global |
| API Routes | `route.ts` in app directory | `pages/api/` |

### Installation

```bash
# Create new Next.js 14+ project with App Router
npx create-next-app@latest my-app

# Or with specific options
npx create-next-app@latest my-app --typescript --tailwind --app --use-npm

# Install dependencies
cd my-app
npm install
```

### Basic Project Structure

```
my-app/
├── app/
│   ├── layout.tsx          # Root layout
│   ├── page.tsx            # Home page (/)
│   ├── loading.tsx         # Loading UI
│   ├── error.tsx           # Error UI
│   ├── not-found.tsx       # 404 page
│   ├── globals.css         # Global styles
│   └── api/
│       └── route.ts        # API route
├── public/
│   └── images/
├── components/
│   ├── ui/
│   └── shared/
├── lib/
│   ├── utils.ts
│   └── api.ts
├── next.config.js
├── tailwind.config.js
└── tsconfig.json
```

---

## App Router Fundamentals

### File-Based Routing

Routes are defined by folder structure in the `app/` directory.

```
app/
├── page.tsx                    # / (home)
├── about/
│   └── page.tsx               # /about
├── blog/
│   ├── page.tsx               # /blog
│   └── [slug]/
│       └── page.tsx           # /blog/my-post
├── dashboard/
│   ├── layout.tsx             # Shared dashboard layout
│   ├── page.tsx               # /dashboard
│   ├── settings/
│   │   └── page.tsx           # /dashboard/settings
│   └── analytics/
│       └── page.tsx           # /dashboard/analytics
```

### Special Files

**page.tsx** - Defines a route's UI
```typescript
// app/about/page.tsx
export default function AboutPage() {
  return <h1>About Us</h1>
}
```

**layout.tsx** - Shared UI for multiple pages
```typescript
// app/dashboard/layout.tsx
export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <div className="flex">
      <aside className="w-64 bg-gray-100">
        <nav>{/* Sidebar navigation */}</nav>
      </aside>
      <main className="flex-1">{children}</main>
    </div>
  )
}
```

**loading.tsx** - Loading UI with Suspense
```typescript
// app/dashboard/loading.tsx
export default function Loading() {
  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600" />
    </div>
  )
}
```

**error.tsx** - Error boundary
```typescript
// app/dashboard/error.tsx
'use client' // Error components must be Client Components

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string }
  reset: () => void
}) {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen">
      <h2 className="text-2xl font-bold mb-4">Something went wrong!</h2>
      <p className="text-gray-600 mb-4">{error.message}</p>
      <button
        onClick={reset}
        className="px-4 py-2 bg-blue-600 text-white rounded"
      >
        Try again
      </button>
    </div>
  )
}
```

**not-found.tsx** - 404 page
```typescript
// app/not-found.tsx
import Link from 'next/link'

export default function NotFound() {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen">
      <h2 className="text-4xl font-bold mb-4">404</h2>
      <p className="text-gray-600 mb-4">Page not found</p>
      <Link href="/" className="text-blue-600 hover:underline">
        Go home
      </Link>
    </div>
  )
}
```

### Dynamic Routes

**Single Dynamic Segment:**
```typescript
// app/blog/[slug]/page.tsx
export default function BlogPost({
  params,
}: {
  params: { slug: string }
}) {
  return <h1>Post: {params.slug}</h1>
}

// Matches: /blog/my-post, /blog/another-post
```

**Multiple Dynamic Segments:**
```typescript
// app/shop/[category]/[productId]/page.tsx
export default function Product({
  params,
}: {
  params: { category: string; productId: string }
}) {
  return (
    <div>
      <p>Category: {params.category}</p>
      <p>Product: {params.productId}</p>
    </div>
  )
}

// Matches: /shop/electronics/123, /shop/books/456
```

**Catch-All Routes:**
```typescript
// app/docs/[...slug]/page.tsx
export default function Docs({
  params,
}: {
  params: { slug: string[] }
}) {
  return <h1>Docs: {params.slug.join('/')}</h1>
}

// Matches: /docs/a, /docs/a/b, /docs/a/b/c
// params.slug = ['a'], ['a', 'b'], ['a', 'b', 'c']
```

**Optional Catch-All Routes:**
```typescript
// app/shop/[[...slug]]/page.tsx
export default function Shop({
  params,
}: {
  params: { slug?: string[] }
}) {
  if (!params.slug) {
    return <h1>Shop Home</h1>
  }
  return <h1>Category: {params.slug.join('/')}</h1>
}

// Matches: /shop, /shop/electronics, /shop/electronics/phones
```

### Route Groups

Organize routes without affecting URL structure using `(folder)` syntax.

```
app/
├── (marketing)/
│   ├── layout.tsx        # Marketing layout
│   ├── page.tsx          # / (home)
│   └── about/
│       └── page.tsx      # /about
├── (shop)/
│   ├── layout.tsx        # Shop layout
│   ├── products/
│   │   └── page.tsx      # /products
│   └── cart/
│       └── page.tsx      # /cart
└── dashboard/
    └── page.tsx          # /dashboard
```

**Marketing Layout:**
```typescript
// app/(marketing)/layout.tsx
export default function MarketingLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <>
      <nav className="bg-white shadow">{/* Marketing nav */}</nav>
      {children}
      <footer className="bg-gray-900 text-white">{/* Marketing footer */}</footer>
    </>
  )
}
```

### Parallel Routes

Render multiple pages in the same layout using slots (`@folder` syntax).

```
app/
├── layout.tsx
├── page.tsx
├── @analytics/
│   └── page.tsx
└── @team/
    └── page.tsx
```

```typescript
// app/layout.tsx
export default function Layout({
  children,
  analytics,
  team,
}: {
  children: React.ReactNode
  analytics: React.ReactNode
  team: React.ReactNode
}) {
  return (
    <>
      {children}
      <div className="grid grid-cols-2 gap-4">
        {analytics}
        {team}
      </div>
    </>
  )
}
```

### Route Handlers (API Routes)

Create API endpoints with `route.ts` files.

```typescript
// app/api/users/route.ts
import { NextRequest, NextResponse } from 'next/server'

// GET /api/users
export async function GET(request: NextRequest) {
  const searchParams = request.nextUrl.searchParams
  const query = searchParams.get('query')

  const users = await fetchUsers(query)

  return NextResponse.json({ users })
}

// POST /api/users
export async function POST(request: NextRequest) {
  const body = await request.json()

  const user = await createUser(body)

  return NextResponse.json({ user }, { status: 201 })
}
```

**Dynamic Route Handlers:**
```typescript
// app/api/users/[id]/route.ts
import { NextRequest, NextResponse } from 'next/server'

export async function GET(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  const user = await fetchUser(params.id)

  if (!user) {
    return NextResponse.json(
      { error: 'User not found' },
      { status: 404 }
    )
  }

  return NextResponse.json({ user })
}

export async function PATCH(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  const body = await request.json()
  const user = await updateUser(params.id, body)

  return NextResponse.json({ user })
}

export async function DELETE(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  await deleteUser(params.id)
  return new NextResponse(null, { status: 204 })
}
```

---

## Server vs Client Components

### Understanding the Difference

**Server Components (default):**
- ✅ Render on the server
- ✅ Can directly access backend resources (databases, APIs)
- ✅ Keep sensitive data on server
- ✅ Reduce client bundle size
- ❌ Cannot use hooks (useState, useEffect, etc.)
- ❌ Cannot use browser APIs
- ❌ Cannot use event handlers

**Client Components:**
- ✅ Render on client (after hydration)
- ✅ Can use hooks (useState, useEffect, etc.)
- ✅ Can use event handlers (onClick, onChange, etc.)
- ✅ Can use browser APIs
- ❌ Cannot directly access backend resources
- ❌ Increase client bundle size

### When to Use Each

**Use Server Components for:**
- Data fetching
- Accessing backend resources directly
- Keeping sensitive information on server (API keys, tokens)
- Reducing client-side JavaScript
- Static content

**Use Client Components for:**
- Interactivity (onClick, onChange, etc.)
- State management (useState, useReducer)
- Effects (useEffect)
- Browser APIs (localStorage, geolocation, etc.)
- Custom hooks
- Event listeners

### Server Component Example

```typescript
// app/posts/page.tsx
// Server Component (default - no 'use client')

async function getPosts() {
  // Direct database access or API call
  const res = await fetch('https://api.example.com/posts', {
    cache: 'no-store', // Dynamic data
  })
  return res.json()
}

export default async function PostsPage() {
  const posts = await getPosts()

  return (
    <div>
      <h1>Posts</h1>
      {posts.map((post) => (
        <article key={post.id}>
          <h2>{post.title}</h2>
          <p>{post.excerpt}</p>
        </article>
      ))}
    </div>
  )
}
```

### Client Component Example

```typescript
// components/SearchBar.tsx
'use client' // Mark as Client Component

import { useState } from 'react'

export function SearchBar() {
  const [query, setQuery] = useState('')

  const handleSearch = () => {
    console.log('Searching for:', query)
  }

  return (
    <div>
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Search..."
      />
      <button onClick={handleSearch}>Search</button>
    </div>
  )
}
```

### Composing Server and Client Components

**✅ CORRECT - Client Component inside Server Component:**
```typescript
// app/page.tsx (Server Component)
import { SearchBar } from '@/components/SearchBar' // Client Component

async function getData() {
  const res = await fetch('https://api.example.com/data')
  return res.json()
}

export default async function Page() {
  const data = await getData()

  return (
    <div>
      <SearchBar /> {/* Client Component */}
      <DataDisplay data={data} /> {/* Server Component */}
    </div>
  )
}
```

**✅ CORRECT - Passing Server Component as children to Client Component:**
```typescript
// components/ClientWrapper.tsx
'use client'

export function ClientWrapper({ children }: { children: React.ReactNode }) {
  return <div className="wrapper">{children}</div>
}

// app/page.tsx (Server Component)
import { ClientWrapper } from '@/components/ClientWrapper'

async function getData() {
  const res = await fetch('https://api.example.com/data')
  return res.json()
}

async function ServerData() {
  const data = await getData()
  return <div>{JSON.stringify(data)}</div>
}

export default function Page() {
  return (
    <ClientWrapper>
      <ServerData /> {/* Server Component passed as children */}
    </ClientWrapper>
  )
}
```

**❌ WRONG - Importing Server Component into Client Component:**
```typescript
// components/ClientComponent.tsx
'use client'

import { ServerComponent } from './ServerComponent' // ❌ Won't work!

export function ClientComponent() {
  return (
    <div>
      <ServerComponent /> {/* ❌ This will be a Client Component now */}
    </div>
  )
}
```

### Server Actions

Server-side functions that can be called from Client Components.

```typescript
// app/actions.ts
'use server'

export async function createPost(formData: FormData) {
  const title = formData.get('title') as string
  const content = formData.get('content') as string

  // Direct database access
  const post = await db.post.create({
    data: { title, content },
  })

  return { success: true, post }
}

// components/CreatePostForm.tsx
'use client'

import { createPost } from '@/app/actions'

export function CreatePostForm() {
  return (
    <form action={createPost}>
      <input name="title" required />
      <textarea name="content" required />
      <button type="submit">Create Post</button>
    </form>
  )
}
```

---

## Data Fetching

### Server Component Data Fetching

**Basic Async Data Fetching:**
```typescript
// app/posts/page.tsx
async function getPosts() {
  const res = await fetch('https://api.example.com/posts')

  if (!res.ok) {
    throw new Error('Failed to fetch posts')
  }

  return res.json()
}

export default async function PostsPage() {
  const posts = await getPosts()

  return (
    <div>
      {posts.map((post) => (
        <article key={post.id}>{post.title}</article>
      ))}
    </div>
  )
}
```

### Caching Strategies

**Static Data (cached by default):**
```typescript
// Cached indefinitely (default)
const res = await fetch('https://api.example.com/posts')

// Equivalent to:
const res = await fetch('https://api.example.com/posts', {
  cache: 'force-cache',
})
```

**Dynamic Data (no cache):**
```typescript
// Fetch on every request
const res = await fetch('https://api.example.com/posts', {
  cache: 'no-store',
})
```

**Revalidate at Interval:**
```typescript
// Revalidate every 60 seconds
const res = await fetch('https://api.example.com/posts', {
  next: { revalidate: 60 },
})
```

**Route Segment Config:**
```typescript
// app/posts/page.tsx
export const revalidate = 3600 // Revalidate every hour

export default async function PostsPage() {
  const res = await fetch('https://api.example.com/posts')
  const posts = await res.json()

  return <div>{/* ... */}</div>
}

// Dynamic rendering (always fresh)
export const dynamic = 'force-dynamic'

// Static rendering (build time)
export const dynamic = 'force-static'
```

### Parallel Data Fetching

```typescript
// ✅ GOOD - Parallel fetching
async function getData() {
  const [posts, users, comments] = await Promise.all([
    fetch('https://api.example.com/posts').then(r => r.json()),
    fetch('https://api.example.com/users').then(r => r.json()),
    fetch('https://api.example.com/comments').then(r => r.json()),
  ])

  return { posts, users, comments }
}

export default async function Page() {
  const { posts, users, comments } = await getData()
  // All three requests happened in parallel
}
```

### Sequential Data Fetching

```typescript
// When one request depends on another
async function getData(userId: string) {
  // First, get user
  const user = await fetch(`https://api.example.com/users/${userId}`)
    .then(r => r.json())

  // Then, get their posts (depends on user data)
  const posts = await fetch(`https://api.example.com/posts?userId=${user.id}`)
    .then(r => r.json())

  return { user, posts }
}
```

### Streaming with Suspense

```typescript
// app/dashboard/page.tsx
import { Suspense } from 'react'

async function Analytics() {
  // Slow data fetch
  const analytics = await fetch('https://api.example.com/analytics', {
    cache: 'no-store',
  }).then(r => r.json())

  return <div>{/* Analytics UI */}</div>
}

async function RecentActivity() {
  // Fast data fetch
  const activity = await fetch('https://api.example.com/activity', {
    cache: 'no-store',
  }).then(r => r.json())

  return <div>{/* Activity UI */}</div>
}

export default function Dashboard() {
  return (
    <div>
      <h1>Dashboard</h1>

      {/* Fast content shows immediately */}
      <Suspense fallback={<div>Loading activity...</div>}>
        <RecentActivity />
      </Suspense>

      {/* Slow content streams in when ready */}
      <Suspense fallback={<div>Loading analytics...</div>}>
        <Analytics />
      </Suspense>
    </div>
  )
}
```

### Error Handling

```typescript
// app/posts/page.tsx
async function getPosts() {
  try {
    const res = await fetch('https://api.example.com/posts')

    if (!res.ok) {
      throw new Error(`HTTP error! status: ${res.status}`)
    }

    return res.json()
  } catch (error) {
    console.error('Failed to fetch posts:', error)
    throw error // Will be caught by error.tsx
  }
}

export default async function PostsPage() {
  const posts = await getPosts()

  return <div>{/* ... */}</div>
}

// app/posts/error.tsx
'use client'

export default function Error({
  error,
  reset,
}: {
  error: Error
  reset: () => void
}) {
  return (
    <div>
      <h2>Failed to load posts</h2>
      <p>{error.message}</p>
      <button onClick={reset}>Try again</button>
    </div>
  )
}
```

### Request Deduplication

Next.js automatically deduplicates identical fetch requests.

```typescript
// Both components make the same request
async function Header() {
  const data = await fetch('https://api.example.com/data').then(r => r.json())
  return <header>{data.title}</header>
}

async function Content() {
  const data = await fetch('https://api.example.com/data').then(r => r.json())
  return <main>{data.content}</main>
}

export default function Page() {
  return (
    <>
      <Header /> {/* First fetch */}
      <Content /> {/* Deduplicated - uses cached result */}
    </>
  )
}
// Only one network request is made!
```

---

## Routing & Navigation

### Link Component

```typescript
import Link from 'next/link'

export function Navigation() {
  return (
    <nav>
      {/* Basic link */}
      <Link href="/about">About</Link>

      {/* Dynamic route */}
      <Link href={`/posts/${post.id}`}>Read Post</Link>

      {/* With query params */}
      <Link href={{ pathname: '/search', query: { q: 'nextjs' } }}>
        Search
      </Link>

      {/* External link (uses <a> tag) */}
      <Link href="https://example.com" target="_blank" rel="noopener">
        External
      </Link>

      {/* Active link styling */}
      <Link
        href="/dashboard"
        className={pathname === '/dashboard' ? 'active' : ''}
      >
        Dashboard
      </Link>
    </nav>
  )
}
```

### useRouter Hook

```typescript
'use client'

import { useRouter } from 'next/navigation'

export function LoginForm() {
  const router = useRouter()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    const success = await login()

    if (success) {
      router.push('/dashboard')
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <button type="submit">Login</button>
    </form>
  )
}

// Router methods:
// router.push('/path')           - Navigate to route
// router.replace('/path')        - Replace current route
// router.refresh()               - Refresh current route
// router.back()                  - Go back in history
// router.forward()               - Go forward in history
// router.prefetch('/path')       - Prefetch route
```

### usePathname Hook

```typescript
'use client'

import { usePathname } from 'next/navigation'
import Link from 'next/link'

export function Navigation() {
  const pathname = usePathname()

  return (
    <nav>
      <Link
        href="/dashboard"
        className={pathname === '/dashboard' ? 'text-blue-600' : 'text-gray-600'}
      >
        Dashboard
      </Link>
      <Link
        href="/settings"
        className={pathname === '/settings' ? 'text-blue-600' : 'text-gray-600'}
      >
        Settings
      </Link>
    </nav>
  )
}
```

### useSearchParams Hook

```typescript
'use client'

import { useSearchParams } from 'next/navigation'

export function SearchResults() {
  const searchParams = useSearchParams()

  const query = searchParams.get('q')
  const page = searchParams.get('page') || '1'
  const sort = searchParams.get('sort') || 'recent'

  return (
    <div>
      <p>Search: {query}</p>
      <p>Page: {page}</p>
      <p>Sort: {sort}</p>
    </div>
  )
}

// URL: /search?q=nextjs&page=2&sort=popular
// query = "nextjs"
// page = "2"
// sort = "popular"
```

### Reading searchParams in Server Components

```typescript
// app/search/page.tsx
export default function SearchPage({
  searchParams,
}: {
  searchParams: { q?: string; page?: string }
}) {
  const query = searchParams.q || ''
  const page = parseInt(searchParams.page || '1')

  return (
    <div>
      <h1>Search Results for: {query}</h1>
      <p>Page {page}</p>
    </div>
  )
}
```

### Programmatic Navigation with Search Params

```typescript
'use client'

import { useRouter, useSearchParams } from 'next/navigation'

export function Filters() {
  const router = useRouter()
  const searchParams = useSearchParams()

  const updateFilter = (key: string, value: string) => {
    const params = new URLSearchParams(searchParams.toString())
    params.set(key, value)
    router.push(`?${params.toString()}`)
  }

  return (
    <div>
      <button onClick={() => updateFilter('sort', 'recent')}>
        Recent
      </button>
      <button onClick={() => updateFilter('sort', 'popular')}>
        Popular
      </button>
    </div>
  )
}
```

### Route Prefetching

```typescript
'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'

export function ProductCard({ product }) {
  const router = useRouter()

  // Prefetch on hover
  const handleMouseEnter = () => {
    router.prefetch(`/products/${product.id}`)
  }

  return (
    <div onMouseEnter={handleMouseEnter}>
      <h3>{product.name}</h3>
      <Link href={`/products/${product.id}`}>View Details</Link>
    </div>
  )
}
```

---

## Styling

### CSS Modules

```typescript
// app/page.module.css
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.title {
  font-size: 2rem;
  font-weight: bold;
  color: #333;
}

// app/page.tsx
import styles from './page.module.css'

export default function Page() {
  return (
    <div className={styles.container}>
      <h1 className={styles.title}>Welcome</h1>
    </div>
  )
}
```

### Tailwind CSS

**Installation:**
```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

**Configuration:**
```javascript
// tailwind.config.js
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: '#0070f3',
      },
    },
  },
  plugins: [],
}
```

**Usage:**
```typescript
// app/page.tsx
export default function Page() {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <h1 className="text-4xl font-bold text-gray-900 mb-4">
        Welcome
      </h1>
      <button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded">
        Get Started
      </button>
    </div>
  )
}
```

### Global Styles

```css
/* app/globals.css */
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  html {
    scroll-behavior: smooth;
  }

  body {
    @apply bg-white text-gray-900;
  }
}

@layer components {
  .btn-primary {
    @apply bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded;
  }
}
```

```typescript
// app/layout.tsx
import './globals.css'

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
```

### Font Optimization

```typescript
// app/layout.tsx
import { Inter, Roboto_Mono } from 'next/font/google'

const inter = Inter({
  subsets: ['latin'],
  display: 'swap',
  variable: '--font-inter',
})

const robotoMono = Roboto_Mono({
  subsets: ['latin'],
  display: 'swap',
  variable: '--font-roboto-mono',
})

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className={`${inter.variable} ${robotoMono.variable}`}>
      <body className="font-sans">{children}</body>
    </html>
  )
}
```

```css
/* tailwind.config.js */
module.exports = {
  theme: {
    extend: {
      fontFamily: {
        sans: ['var(--font-inter)'],
        mono: ['var(--font-roboto-mono)'],
      },
    },
  },
}
```

### Responsive Design

```typescript
export function Hero() {
  return (
    <section className="
      px-4 py-8
      sm:px-6 sm:py-12
      md:px-8 md:py-16
      lg:px-12 lg:py-24
    ">
      <h1 className="
        text-3xl
        sm:text-4xl
        md:text-5xl
        lg:text-6xl
        font-bold
      ">
        Responsive Heading
      </h1>

      <div className="
        grid grid-cols-1
        sm:grid-cols-2
        lg:grid-cols-3
        gap-4
      ">
        {/* Cards */}
      </div>
    </section>
  )
}
```

---

## State Management

### Client-Side State

**useState:**
```typescript
'use client'

import { useState } from 'react'

export function Counter() {
  const [count, setCount] = useState(0)

  return (
    <div>
      <p>Count: {count}</p>
      <button onClick={() => setCount(count + 1)}>Increment</button>
    </div>
  )
}
```

**useReducer:**
```typescript
'use client'

import { useReducer } from 'react'

type State = { count: number }
type Action = { type: 'increment' | 'decrement' | 'reset' }

function reducer(state: State, action: Action): State {
  switch (action.type) {
    case 'increment':
      return { count: state.count + 1 }
    case 'decrement':
      return { count: state.count - 1 }
    case 'reset':
      return { count: 0 }
    default:
      return state
  }
}

export function Counter() {
  const [state, dispatch] = useReducer(reducer, { count: 0 })

  return (
    <div>
      <p>Count: {state.count}</p>
      <button onClick={() => dispatch({ type: 'increment' })}>+</button>
      <button onClick={() => dispatch({ type: 'decrement' })}>-</button>
      <button onClick={() => dispatch({ type: 'reset' })}>Reset</button>
    </div>
  )
}
```

### Context API

```typescript
// app/providers.tsx
'use client'

import { createContext, useContext, useState } from 'react'

type Theme = 'light' | 'dark'

const ThemeContext = createContext<{
  theme: Theme
  toggleTheme: () => void
}>({
  theme: 'light',
  toggleTheme: () => {},
})

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setTheme] = useState<Theme>('light')

  const toggleTheme = () => {
    setTheme(theme === 'light' ? 'dark' : 'light')
  }

  return (
    <ThemeContext.Provider value={{ theme, toggleTheme }}>
      {children}
    </ThemeContext.Provider>
  )
}

export const useTheme = () => useContext(ThemeContext)

// app/layout.tsx
import { ThemeProvider } from './providers'

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html>
      <body>
        <ThemeProvider>{children}</ThemeProvider>
      </body>
    </html>
  )
}

// components/ThemeToggle.tsx
'use client'

import { useTheme } from '@/app/providers'

export function ThemeToggle() {
  const { theme, toggleTheme } = useTheme()

  return (
    <button onClick={toggleTheme}>
      Current theme: {theme}
    </button>
  )
}
```

### URL State with searchParams

```typescript
// app/products/page.tsx
export default function ProductsPage({
  searchParams,
}: {
  searchParams: { category?: string; sort?: string }
}) {
  const category = searchParams.category || 'all'
  const sort = searchParams.sort || 'recent'

  // State is in URL - shareable, bookmark-able
  return <ProductList category={category} sort={sort} />
}

// components/ProductFilters.tsx
'use client'

import { useRouter, useSearchParams } from 'next/navigation'

export function ProductFilters() {
  const router = useRouter()
  const searchParams = useSearchParams()

  const updateParams = (key: string, value: string) => {
    const params = new URLSearchParams(searchParams.toString())
    params.set(key, value)
    router.push(`?${params.toString()}`)
  }

  return (
    <div>
      <select onChange={(e) => updateParams('category', e.target.value)}>
        <option value="all">All</option>
        <option value="electronics">Electronics</option>
      </select>

      <select onChange={(e) => updateParams('sort', e.target.value)}>
        <option value="recent">Recent</option>
        <option value="popular">Popular</option>
      </select>
    </div>
  )
}
```

### Server State vs Client State

```typescript
// ✅ GOOD - Separation of concerns

// Server Component - handles server state (data fetching)
async function ProductList({ category }: { category: string }) {
  const products = await fetchProducts(category)

  return (
    <div>
      {products.map((product) => (
        <ProductCard key={product.id} product={product} />
      ))}
    </div>
  )
}

// Client Component - handles client state (UI interactions)
'use client'

function ProductCard({ product }) {
  const [isLiked, setIsLiked] = useState(false)

  return (
    <div>
      <h3>{product.name}</h3>
      <button onClick={() => setIsLiked(!isLiked)}>
        {isLiked ? '❤️' : '🤍'}
      </button>
    </div>
  )
}
```

---

## Forms & Mutations

### Server Actions

```typescript
// app/actions.ts
'use server'

import { revalidatePath } from 'next/cache'
import { redirect } from 'next/navigation'

export async function createPost(formData: FormData) {
  const title = formData.get('title') as string
  const content = formData.get('content') as string

  // Validate
  if (!title || !content) {
    return { error: 'Title and content are required' }
  }

  // Create post
  const post = await db.post.create({
    data: { title, content },
  })

  // Revalidate cache
  revalidatePath('/posts')

  // Redirect
  redirect(`/posts/${post.id}`)
}
```

### Form with Server Action

```typescript
// components/CreatePostForm.tsx
import { createPost } from '@/app/actions'

export function CreatePostForm() {
  return (
    <form action={createPost}>
      <input name="title" placeholder="Title" required />
      <textarea name="content" placeholder="Content" required />
      <button type="submit">Create Post</button>
    </form>
  )
}
```

### Progressive Enhancement with useFormStatus

```typescript
// components/SubmitButton.tsx
'use client'

import { useFormStatus } from 'react-dom'

export function SubmitButton() {
  const { pending } = useFormStatus()

  return (
    <button type="submit" disabled={pending}>
      {pending ? 'Creating...' : 'Create Post'}
    </button>
  )
}

// components/CreatePostForm.tsx
import { createPost } from '@/app/actions'
import { SubmitButton } from './SubmitButton'

export function CreatePostForm() {
  return (
    <form action={createPost}>
      <input name="title" placeholder="Title" required />
      <textarea name="content" placeholder="Content" required />
      <SubmitButton />
    </form>
  )
}
```

### Form Validation with Zod

```typescript
// app/actions.ts
'use server'

import { z } from 'zod'

const PostSchema = z.object({
  title: z.string().min(5, 'Title must be at least 5 characters'),
  content: z.string().min(10, 'Content must be at least 10 characters'),
  published: z.boolean().default(false),
})

export async function createPost(formData: FormData) {
  const validatedFields = PostSchema.safeParse({
    title: formData.get('title'),
    content: formData.get('content'),
    published: formData.get('published') === 'on',
  })

  if (!validatedFields.success) {
    return {
      errors: validatedFields.error.flatten().fieldErrors,
    }
  }

  const { title, content, published } = validatedFields.data

  await db.post.create({
    data: { title, content, published },
  })

  revalidatePath('/posts')
  redirect('/posts')
}
```

### Client-Side Form with Error Handling

```typescript
// components/CreatePostForm.tsx
'use client'

import { useFormState, useFormStatus } from 'react-dom'
import { createPost } from '@/app/actions'

function SubmitButton() {
  const { pending } = useFormStatus()

  return (
    <button type="submit" disabled={pending}>
      {pending ? 'Creating...' : 'Create Post'}
    </button>
  )
}

export function CreatePostForm() {
  const [state, formAction] = useFormState(createPost, { errors: {} })

  return (
    <form action={formAction}>
      <div>
        <label htmlFor="title">Title</label>
        <input id="title" name="title" />
        {state?.errors?.title && (
          <p className="text-red-600">{state.errors.title[0]}</p>
        )}
      </div>

      <div>
        <label htmlFor="content">Content</label>
        <textarea id="content" name="content" />
        {state?.errors?.content && (
          <p className="text-red-600">{state.errors.content[0]}</p>
        )}
      </div>

      <SubmitButton />
    </form>
  )
}
```

### Optimistic Updates

```typescript
// app/posts/page.tsx
'use client'

import { useOptimistic } from 'react'
import { likePost } from '@/app/actions'

export function PostList({ posts }: { posts: Post[] }) {
  const [optimisticPosts, addOptimisticPost] = useOptimistic(
    posts,
    (state, newLikes: { id: string; likes: number }) =>
      state.map((post) =>
        post.id === newLikes.id
          ? { ...post, likes: newLikes.likes }
          : post
      )
  )

  const handleLike = async (postId: string, currentLikes: number) => {
    // Optimistically update UI
    addOptimisticPost({ id: postId, likes: currentLikes + 1 })

    // Perform server action
    await likePost(postId)
  }

  return (
    <div>
      {optimisticPosts.map((post) => (
        <div key={post.id}>
          <h3>{post.title}</h3>
          <button onClick={() => handleLike(post.id, post.likes)}>
            ❤️ {post.likes}
          </button>
        </div>
      ))}
    </div>
  )
}
```

---

## API Integration

### Calling External APIs from Server Components

```typescript
// app/weather/page.tsx
async function getWeather(city: string) {
  const res = await fetch(
    `https://api.openweathermap.org/data/2.5/weather?q=${city}&appid=${process.env.WEATHER_API_KEY}`,
    { cache: 'no-store' }
  )

  if (!res.ok) {
    throw new Error('Failed to fetch weather')
  }

  return res.json()
}

export default async function WeatherPage({
  searchParams,
}: {
  searchParams: { city: string }
}) {
  const city = searchParams.city || 'London'
  const weather = await getWeather(city)

  return (
    <div>
      <h1>Weather in {city}</h1>
      <p>Temperature: {weather.main.temp}°C</p>
    </div>
  )
}
```

### Route Handlers for Custom API

```typescript
// app/api/posts/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { auth } from '@/lib/auth'

export async function GET(request: NextRequest) {
  const searchParams = request.nextUrl.searchParams
  const page = parseInt(searchParams.get('page') || '1')
  const limit = parseInt(searchParams.get('limit') || '10')

  const posts = await db.post.findMany({
    skip: (page - 1) * limit,
    take: limit,
    orderBy: { createdAt: 'desc' },
  })

  return NextResponse.json({ posts, page, limit })
}

export async function POST(request: NextRequest) {
  // Check authentication
  const session = await auth()

  if (!session) {
    return NextResponse.json(
      { error: 'Unauthorized' },
      { status: 401 }
    )
  }

  const body = await request.json()

  const post = await db.post.create({
    data: {
      ...body,
      authorId: session.user.id,
    },
  })

  return NextResponse.json({ post }, { status: 201 })
}
```

### Middleware for Authentication

```typescript
// middleware.ts
import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'
import { getToken } from 'next-auth/jwt'

export async function middleware(request: NextRequest) {
  const token = await getToken({ req: request })

  // Protect dashboard routes
  if (request.nextUrl.pathname.startsWith('/dashboard')) {
    if (!token) {
      return NextResponse.redirect(new URL('/login', request.url))
    }
  }

  // Redirect authenticated users away from auth pages
  if (request.nextUrl.pathname.startsWith('/login')) {
    if (token) {
      return NextResponse.redirect(new URL('/dashboard', request.url))
    }
  }

  return NextResponse.next()
}

export const config = {
  matcher: ['/dashboard/:path*', '/login', '/register'],
}
```

### CORS Configuration

```typescript
// app/api/public/route.ts
import { NextRequest, NextResponse } from 'next/server'

export async function GET(request: NextRequest) {
  const data = { message: 'Public API' }

  return NextResponse.json(data, {
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    },
  })
}

export async function OPTIONS(request: NextRequest) {
  return new NextResponse(null, {
    status: 204,
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    },
  })
}
```

---

## Performance Optimization

### Image Optimization

```typescript
import Image from 'next/image'

export function ProductImage() {
  return (
    <div className="relative w-full h-96">
      {/* Remote image */}
      <Image
        src="https://example.com/product.jpg"
        alt="Product"
        fill
        sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
        className="object-cover"
        priority // Load immediately for above-the-fold images
      />

      {/* Local image */}
      <Image
        src="/images/product.jpg"
        alt="Product"
        width={600}
        height={400}
        quality={85}
        placeholder="blur"
        blurDataURL="data:image/jpeg;base64,..."
      />
    </div>
  )
}

// next.config.js - Allow remote images
module.exports = {
  images: {
    remotePatterns: [
      {
        protocol: 'https',
        hostname: 'example.com',
        port: '',
        pathname: '/images/**',
      },
    ],
  },
}
```

### Code Splitting & Lazy Loading

```typescript
import dynamic from 'next/dynamic'

// Lazy load Client Component
const HeavyComponent = dynamic(() => import('@/components/HeavyComponent'), {
  loading: () => <p>Loading...</p>,
  ssr: false, // Disable server-side rendering for this component
})

export default function Page() {
  return (
    <div>
      <h1>Page Title</h1>
      <HeavyComponent />
    </div>
  )
}

// Named export
const Chart = dynamic(
  () => import('@/components/Chart').then((mod) => mod.Chart),
  { loading: () => <div>Loading chart...</div> }
)
```

### Static vs Dynamic Rendering

**Static Rendering (Default):**
```typescript
// app/about/page.tsx
// Generated at build time
export default function AboutPage() {
  return <h1>About Us</h1>
}
```

**Dynamic Rendering:**
```typescript
// app/dashboard/page.tsx
// Force dynamic rendering
export const dynamic = 'force-dynamic'

export default async function DashboardPage() {
  const data = await fetch('https://api.example.com/data', {
    cache: 'no-store',
  })

  return <div>{/* ... */}</div>
}
```

**Incremental Static Regeneration (ISR):**
```typescript
// app/posts/page.tsx
// Revalidate every hour
export const revalidate = 3600

async function getPosts() {
  const res = await fetch('https://api.example.com/posts')
  return res.json()
}

export default async function PostsPage() {
  const posts = await getPosts()

  return <div>{/* ... */}</div>
}
```

### Route Segment Config

```typescript
// app/admin/page.tsx
// Force dynamic rendering
export const dynamic = 'force-dynamic'

// Force static rendering
export const dynamic = 'force-static'

// Error if dynamic features used
export const dynamic = 'error'

// Revalidate every 60 seconds
export const revalidate = 60

// Revalidate on every request
export const revalidate = 0

// Cache forever
export const revalidate = false

// Fetch cache default
export const fetchCache = 'default-cache'
export const fetchCache = 'only-cache'
export const fetchCache = 'force-cache'
export const fetchCache = 'default-no-store'
export const fetchCache = 'only-no-store'
export const fetchCache = 'force-no-store'

// Runtime
export const runtime = 'nodejs' // Default
export const runtime = 'edge' // Edge runtime
```

### Metadata for SEO

```typescript
// app/layout.tsx
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: {
    default: 'My App',
    template: '%s | My App',
  },
  description: 'My app description',
  keywords: ['next.js', 'react', 'typescript'],
  authors: [{ name: 'Your Name' }],
  openGraph: {
    title: 'My App',
    description: 'My app description',
    url: 'https://myapp.com',
    siteName: 'My App',
    images: [
      {
        url: 'https://myapp.com/og-image.jpg',
        width: 1200,
        height: 630,
      },
    ],
    locale: 'en_US',
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'My App',
    description: 'My app description',
    images: ['https://myapp.com/twitter-image.jpg'],
  },
}

// app/posts/[slug]/page.tsx
import type { Metadata } from 'next'

export async function generateMetadata({
  params,
}: {
  params: { slug: string }
}): Promise<Metadata> {
  const post = await getPost(params.slug)

  return {
    title: post.title,
    description: post.excerpt,
    openGraph: {
      title: post.title,
      description: post.excerpt,
      images: [post.coverImage],
    },
  }
}
```

---

## Common Patterns

### Authentication Flow

```typescript
// app/login/page.tsx
import { LoginForm } from '@/components/LoginForm'

export default function LoginPage() {
  return (
    <div className="flex min-h-screen items-center justify-center">
      <LoginForm />
    </div>
  )
}

// components/LoginForm.tsx
'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { signIn } from '@/app/actions/auth'

export function LoginForm() {
  const router = useRouter()
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const formData = new FormData(e.currentTarget)

    const result = await signIn(formData)

    if (result.error) {
      setError(result.error)
    } else {
      router.push('/dashboard')
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && <p className="text-red-600">{error}</p>}

      <input
        name="email"
        type="email"
        placeholder="Email"
        required
        className="w-full px-4 py-2 border rounded"
      />

      <input
        name="password"
        type="password"
        placeholder="Password"
        required
        className="w-full px-4 py-2 border rounded"
      />

      <button type="submit" className="w-full bg-blue-600 text-white py-2 rounded">
        Login
      </button>
    </form>
  )
}

// middleware.ts
import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function middleware(request: NextRequest) {
  const token = request.cookies.get('auth-token')

  if (!token && request.nextUrl.pathname.startsWith('/dashboard')) {
    return NextResponse.redirect(new URL('/login', request.url))
  }

  return NextResponse.next()
}

export const config = {
  matcher: '/dashboard/:path*',
}
```

### Dashboard Layout with Nested Navigation

```typescript
// app/dashboard/layout.tsx
import { Sidebar } from '@/components/Sidebar'
import { Header } from '@/components/Header'

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 flex flex-col overflow-hidden">
        <Header />
        <main className="flex-1 overflow-x-hidden overflow-y-auto bg-gray-50 p-6">
          {children}
        </main>
      </div>
    </div>
  )
}

// components/Sidebar.tsx
'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'

const links = [
  { href: '/dashboard', label: 'Overview', icon: '📊' },
  { href: '/dashboard/analytics', label: 'Analytics', icon: '📈' },
  { href: '/dashboard/settings', label: 'Settings', icon: '⚙️' },
]

export function Sidebar() {
  const pathname = usePathname()

  return (
    <aside className="w-64 bg-white shadow-lg">
      <div className="p-6">
        <h2 className="text-2xl font-bold">Dashboard</h2>
      </div>
      <nav className="mt-6">
        {links.map((link) => (
          <Link
            key={link.href}
            href={link.href}
            className={`flex items-center px-6 py-3 ${
              pathname === link.href
                ? 'bg-blue-50 text-blue-600 border-r-4 border-blue-600'
                : 'text-gray-600 hover:bg-gray-50'
            }`}
          >
            <span className="mr-3">{link.icon}</span>
            {link.label}
          </Link>
        ))}
      </nav>
    </aside>
  )
}
```

### Data Table with Filtering and Pagination

```typescript
// app/users/page.tsx
import { UserTable } from '@/components/UserTable'

export default async function UsersPage({
  searchParams,
}: {
  searchParams: { page?: string; search?: string; sort?: string }
}) {
  const page = parseInt(searchParams.page || '1')
  const search = searchParams.search || ''
  const sort = searchParams.sort || 'name'

  const { users, total } = await getUsers({ page, search, sort })

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Users</h1>
      <UserTable users={users} total={total} />
    </div>
  )
}

// components/UserTable.tsx
'use client'

import { useRouter, useSearchParams } from 'next/navigation'

export function UserTable({ users, total }) {
  const router = useRouter()
  const searchParams = useSearchParams()

  const page = parseInt(searchParams.get('page') || '1')
  const pageSize = 10
  const totalPages = Math.ceil(total / pageSize)

  const updateParams = (key: string, value: string) => {
    const params = new URLSearchParams(searchParams.toString())
    params.set(key, value)
    router.push(`?${params.toString()}`)
  }

  return (
    <div>
      {/* Search */}
      <input
        type="text"
        placeholder="Search users..."
        defaultValue={searchParams.get('search') || ''}
        onChange={(e) => updateParams('search', e.target.value)}
        className="mb-4 px-4 py-2 border rounded"
      />

      {/* Table */}
      <table className="w-full bg-white shadow rounded">
        <thead>
          <tr className="bg-gray-50">
            <th
              className="px-6 py-3 text-left cursor-pointer"
              onClick={() => updateParams('sort', 'name')}
            >
              Name
            </th>
            <th className="px-6 py-3 text-left">Email</th>
            <th className="px-6 py-3 text-left">Role</th>
          </tr>
        </thead>
        <tbody>
          {users.map((user) => (
            <tr key={user.id} className="border-t">
              <td className="px-6 py-4">{user.name}</td>
              <td className="px-6 py-4">{user.email}</td>
              <td className="px-6 py-4">{user.role}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {/* Pagination */}
      <div className="flex justify-between items-center mt-4">
        <p className="text-gray-600">
          Showing {(page - 1) * pageSize + 1} - {Math.min(page * pageSize, total)} of {total}
        </p>
        <div className="flex gap-2">
          <button
            onClick={() => updateParams('page', String(page - 1))}
            disabled={page === 1}
            className="px-4 py-2 bg-blue-600 text-white rounded disabled:opacity-50"
          >
            Previous
          </button>
          <button
            onClick={() => updateParams('page', String(page + 1))}
            disabled={page === totalPages}
            className="px-4 py-2 bg-blue-600 text-white rounded disabled:opacity-50"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  )
}
```

### Modal Dialog

```typescript
// app/@modal/(.)photo/[id]/page.tsx
import { Modal } from '@/components/Modal'
import { getPhoto } from '@/lib/api'

export default async function PhotoModal({
  params,
}: {
  params: { id: string }
}) {
  const photo = await getPhoto(params.id)

  return (
    <Modal>
      <img src={photo.url} alt={photo.title} className="w-full" />
      <h2 className="text-2xl font-bold mt-4">{photo.title}</h2>
    </Modal>
  )
}

// components/Modal.tsx
'use client'

import { useRouter } from 'next/navigation'
import { useEffect, useRef } from 'react'

export function Modal({ children }: { children: React.ReactNode }) {
  const router = useRouter()
  const dialogRef = useRef<HTMLDialogElement>(null)

  useEffect(() => {
    dialogRef.current?.showModal()
  }, [])

  const onClose = () => {
    router.back()
  }

  return (
    <dialog
      ref={dialogRef}
      onClose={onClose}
      className="backdrop:bg-black/50 rounded-lg p-6 max-w-2xl"
    >
      <button
        onClick={onClose}
        className="absolute top-4 right-4 text-gray-500 hover:text-gray-700"
      >
        ✕
      </button>
      {children}
    </dialog>
  )
}
```

### Toast Notifications

```typescript
// app/providers.tsx
'use client'

import { Toaster } from 'react-hot-toast'

export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <>
      {children}
      <Toaster position="top-right" />
    </>
  )
}

// app/actions.ts
'use server'

import { revalidatePath } from 'next/cache'

export async function deletePost(postId: string) {
  await db.post.delete({ where: { id: postId } })
  revalidatePath('/posts')
  return { success: true, message: 'Post deleted successfully' }
}

// components/DeleteButton.tsx
'use client'

import toast from 'react-hot-toast'
import { deletePost } from '@/app/actions'

export function DeleteButton({ postId }: { postId: string }) {
  const handleDelete = async () => {
    try {
      const result = await deletePost(postId)
      toast.success(result.message)
    } catch (error) {
      toast.error('Failed to delete post')
    }
  }

  return (
    <button onClick={handleDelete} className="text-red-600">
      Delete
    </button>
  )
}
```

---

## Common Pitfalls to Avoid

### 1. Using Client Hooks in Server Components

```typescript
// ❌ WRONG - useState in Server Component
export default function Page() {
  const [count, setCount] = useState(0) // ❌ Error!

  return <button onClick={() => setCount(count + 1)}>Count: {count}</button>
}

// ✅ CORRECT - Mark as Client Component
'use client'

import { useState } from 'react'

export default function Page() {
  const [count, setCount] = useState(0)

  return <button onClick={() => setCount(count + 1)}>Count: {count}</button>
}
```

### 2. Not Awaiting Async Server Components

```typescript
// ❌ WRONG - Not awaiting
export default function Page() {
  const data = getData() // ❌ Returns Promise, not data

  return <div>{data.title}</div> // ❌ Error!
}

// ✅ CORRECT - Await the data
export default async function Page() {
  const data = await getData()

  return <div>{data.title}</div>
}
```

### 3. Fetching in Client Components Without SWR/React Query

```typescript
// ❌ WRONG - useEffect for data fetching
'use client'

import { useEffect, useState } from 'react'

export default function Page() {
  const [data, setData] = useState(null)

  useEffect(() => {
    fetch('/api/data')
      .then(r => r.json())
      .then(setData)
  }, [])

  return <div>{data?.title}</div>
}

// ✅ CORRECT - Fetch in Server Component
async function getData() {
  const res = await fetch('https://api.example.com/data')
  return res.json()
}

export default async function Page() {
  const data = await getData()

  return <div>{data.title}</div>
}
```

### 4. Not Using unique() with joinedload

```typescript
// ❌ WRONG - Duplicate results
'use client'

import { useEffect, useState } from 'react'

export function Users() {
  const [users, setUsers] = useState([])

  useEffect(() => {
    // This will cause duplicate users if they have multiple posts
    fetch('/api/users?include=posts')
      .then(r => r.json())
      .then(setUsers)
  }, [])

  return <div>{users.length} users</div> // ❌ May be inflated count
}

// ✅ CORRECT - Handle deduplication or use proper query
async function getUsers() {
  const users = await db.user.findMany({
    include: { posts: true },
  })
  return users
}

export default async function UsersPage() {
  const users = await getUsers()

  return <div>{users.length} users</div>
}
```

### 5. Mutating State in Server Components

```typescript
// ❌ WRONG - Cannot mutate in Server Component
let globalCount = 0

export default function Page() {
  globalCount++ // ❌ This won't work as expected

  return <div>Count: {globalCount}</div>
}

// ✅ CORRECT - Use Client Component for state
'use client'

import { useState } from 'react'

export default function Page() {
  const [count, setCount] = useState(0)

  return (
    <div>
      <p>Count: {count}</p>
      <button onClick={() => setCount(count + 1)}>Increment</button>
    </div>
  )
}
```

### 6. Not Handling Loading and Error States

```typescript
// ❌ WRONG - No loading or error handling
export default async function Page() {
  const data = await getData() // What if this fails or is slow?

  return <div>{data.title}</div>
}

// ✅ CORRECT - Use loading.tsx and error.tsx
// app/posts/loading.tsx
export default function Loading() {
  return <div>Loading posts...</div>
}

// app/posts/error.tsx
'use client'

export default function Error({ error, reset }) {
  return (
    <div>
      <h2>Error loading posts</h2>
      <p>{error.message}</p>
      <button onClick={reset}>Try again</button>
    </div>
  )
}

// app/posts/page.tsx
export default async function PostsPage() {
  const posts = await getPosts()

  return <div>{/* ... */}</div>
}
```

### 7. Incorrect Image Configuration

```typescript
// ❌ WRONG - No size specified
<Image src="/photo.jpg" alt="Photo" /> // ❌ Error!

// ❌ WRONG - Remote image not allowed
<Image src="https://example.com/photo.jpg" alt="Photo" width={500} height={300} />
// ❌ Error if domain not configured

// ✅ CORRECT - Specify dimensions
<Image src="/photo.jpg" alt="Photo" width={500} height={300} />

// ✅ CORRECT - Configure remote patterns
// next.config.js
module.exports = {
  images: {
    remotePatterns: [
      {
        protocol: 'https',
        hostname: 'example.com',
      },
    ],
  },
}
```

---

## Decision Trees

### Should I Use a Server or Client Component?

```
Do you need interactivity (onClick, onChange, etc.)?
├─ Yes → Client Component ('use client')
│
└─ No → Do you need hooks (useState, useEffect, etc.)?
        ├─ Yes → Client Component ('use client')
        │
        └─ No → Do you need browser APIs (localStorage, etc.)?
                ├─ Yes → Client Component ('use client')
                │
                └─ No → Do you need to fetch data?
                        ├─ Yes → Server Component (async/await)
                        │
                        └─ No → Server Component (default)
```

### What Caching Strategy Should I Use?

```
Is the data static (doesn't change)?
├─ Yes → Use default cache (force-cache)
│         fetch(url) or fetch(url, { cache: 'force-cache' })
│
└─ No → Does it change frequently (every request)?
        ├─ Yes → No cache (no-store)
        │         fetch(url, { cache: 'no-store' })
        │
        └─ No → Should it update periodically?
                ├─ Yes → Revalidate with ISR
                │         fetch(url, { next: { revalidate: 60 } })
                │         or export const revalidate = 60
                │
                └─ No → Use default cache
```

### How Should I Handle Forms?

```
Is JavaScript required for the form to work?
├─ No → Server Action (progressive enhancement)
│        <form action={serverAction}>
│
└─ Yes → Do you need client-side validation?
         ├─ Yes → Client Component with Server Action
         │         'use client' + useFormState + server action
         │
         └─ No → Do you need optimistic updates?
                 ├─ Yes → useOptimistic + Server Action
                 │
                 └─ No → Server Action
```

---

## Complete Examples

### Example 1: Blog with Authentication

```typescript
// app/layout.tsx
import './globals.css'
import { Inter } from 'next/font/google'
import { Providers } from './providers'

const inter = Inter({ subsets: ['latin'] })

export const metadata = {
  title: 'My Blog',
  description: 'A blog built with Next.js 14',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <Providers>{children}</Providers>
      </body>
    </html>
  )
}

// app/providers.tsx
'use client'

import { SessionProvider } from 'next-auth/react'
import { Toaster } from 'react-hot-toast'

export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <SessionProvider>
      {children}
      <Toaster position="top-right" />
    </SessionProvider>
  )
}

// app/page.tsx
import Link from 'next/link'
import { getPosts } from '@/lib/api'

export default async function HomePage() {
  const posts = await getPosts({ limit: 10 })

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      <h1 className="text-5xl font-bold mb-8">Latest Posts</h1>

      <div className="space-y-8">
        {posts.map((post) => (
          <article key={post.id} className="border-b pb-8">
            <Link href={`/posts/${post.slug}`}>
              <h2 className="text-3xl font-bold hover:text-blue-600 mb-2">
                {post.title}
              </h2>
            </Link>
            <p className="text-gray-600 mb-4">{post.excerpt}</p>
            <div className="flex items-center gap-4 text-sm text-gray-500">
              <span>{post.author.name}</span>
              <span>•</span>
              <time>{new Date(post.createdAt).toLocaleDateString()}</time>
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}

// app/posts/[slug]/page.tsx
import { notFound } from 'next/navigation'
import { getPost } from '@/lib/api'
import { CommentSection } from '@/components/CommentSection'

export async function generateMetadata({
  params,
}: {
  params: { slug: string }
}) {
  const post = await getPost(params.slug)

  if (!post) return {}

  return {
    title: post.title,
    description: post.excerpt,
  }
}

export default async function PostPage({
  params,
}: {
  params: { slug: string }
}) {
  const post = await getPost(params.slug)

  if (!post) {
    notFound()
  }

  return (
    <article className="max-w-4xl mx-auto px-4 py-12">
      <h1 className="text-5xl font-bold mb-4">{post.title}</h1>

      <div className="flex items-center gap-4 text-gray-600 mb-8">
        <span>{post.author.name}</span>
        <span>•</span>
        <time>{new Date(post.createdAt).toLocaleDateString()}</time>
      </div>

      <div className="prose prose-lg max-w-none mb-12">
        {post.content}
      </div>

      <CommentSection postId={post.id} />
    </article>
  )
}

// components/CommentSection.tsx
import { getComments } from '@/lib/api'
import { CommentForm } from './CommentForm'

export async function CommentSection({ postId }: { postId: string }) {
  const comments = await getComments(postId)

  return (
    <div className="border-t pt-8">
      <h2 className="text-2xl font-bold mb-6">
        Comments ({comments.length})
      </h2>

      <CommentForm postId={postId} />

      <div className="space-y-4 mt-8">
        {comments.map((comment) => (
          <div key={comment.id} className="bg-gray-50 p-4 rounded">
            <p className="font-semibold">{comment.author.name}</p>
            <p className="text-gray-600 text-sm mb-2">
              {new Date(comment.createdAt).toLocaleDateString()}
            </p>
            <p>{comment.content}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

// components/CommentForm.tsx
'use client'

import { useSession } from 'next-auth/react'
import { useRouter } from 'next/navigation'
import { createComment } from '@/app/actions'
import toast from 'react-hot-toast'

export function CommentForm({ postId }: { postId: string }) {
  const { data: session } = useSession()
  const router = useRouter()

  if (!session) {
    return (
      <p className="text-gray-600">
        Please <a href="/login" className="text-blue-600">login</a> to comment
      </p>
    )
  }

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const formData = new FormData(e.currentTarget)

    try {
      await createComment(postId, formData)
      toast.success('Comment added!')
      e.currentTarget.reset()
      router.refresh()
    } catch (error) {
      toast.error('Failed to add comment')
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <textarea
        name="content"
        placeholder="Write a comment..."
        required
        className="w-full px-4 py-2 border rounded"
        rows={4}
      />
      <button
        type="submit"
        className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700"
      >
        Post Comment
      </button>
    </form>
  )
}

// app/actions.ts
'use server'

import { revalidatePath } from 'next/cache'
import { auth } from '@/lib/auth'
import { db } from '@/lib/db'

export async function createComment(postId: string, formData: FormData) {
  const session = await auth()

  if (!session) {
    throw new Error('Unauthorized')
  }

  const content = formData.get('content') as string

  await db.comment.create({
    data: {
      content,
      postId,
      authorId: session.user.id,
    },
  })

  revalidatePath(`/posts/[slug]`)
}
```

### Example 2: E-commerce Product Catalog

```typescript
// app/shop/page.tsx
import { getProducts } from '@/lib/api'
import { ProductGrid } from '@/components/ProductGrid'
import { Filters } from '@/components/Filters'

export default async function ShopPage({
  searchParams,
}: {
  searchParams: {
    category?: string
    minPrice?: string
    maxPrice?: string
    sort?: string
    page?: string
  }
}) {
  const filters = {
    category: searchParams.category,
    minPrice: searchParams.minPrice ? parseInt(searchParams.minPrice) : undefined,
    maxPrice: searchParams.maxPrice ? parseInt(searchParams.maxPrice) : undefined,
    sort: searchParams.sort || 'recent',
    page: parseInt(searchParams.page || '1'),
  }

  const { products, total } = await getProducts(filters)

  return (
    <div className="max-w-7xl mx-auto px-4 py-12">
      <h1 className="text-4xl font-bold mb-8">Products</h1>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        <aside className="lg:col-span-1">
          <Filters />
        </aside>

        <main className="lg:col-span-3">
          <ProductGrid products={products} total={total} />
        </main>
      </div>
    </div>
  )
}

// components/ProductGrid.tsx
'use client'

import { useSearchParams, useRouter } from 'next/navigation'
import { ProductCard } from './ProductCard'

export function ProductGrid({ products, total }) {
  const router = useRouter()
  const searchParams = useSearchParams()
  const page = parseInt(searchParams.get('page') || '1')
  const pageSize = 12
  const totalPages = Math.ceil(total / pageSize)

  const changePage = (newPage: number) => {
    const params = new URLSearchParams(searchParams.toString())
    params.set('page', String(newPage))
    router.push(`?${params.toString()}`)
  }

  return (
    <div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        {products.map((product) => (
          <ProductCard key={product.id} product={product} />
        ))}
      </div>

      {/* Pagination */}
      <div className="flex justify-center gap-2">
        <button
          onClick={() => changePage(page - 1)}
          disabled={page === 1}
          className="px-4 py-2 bg-blue-600 text-white rounded disabled:opacity-50"
        >
          Previous
        </button>

        <span className="px-4 py-2">
          Page {page} of {totalPages}
        </span>

        <button
          onClick={() => changePage(page + 1)}
          disabled={page === totalPages}
          className="px-4 py-2 bg-blue-600 text-white rounded disabled:opacity-50"
        >
          Next
        </button>
      </div>
    </div>
  )
}

// components/ProductCard.tsx
'use client'

import Image from 'next/image'
import Link from 'next/link'
import { useState } from 'react'
import { addToCart } from '@/app/actions'
import toast from 'react-hot-toast'

export function ProductCard({ product }) {
  const [isAdding, setIsAdding] = useState(false)

  const handleAddToCart = async () => {
    setIsAdding(true)

    try {
      await addToCart(product.id)
      toast.success('Added to cart!')
    } catch (error) {
      toast.error('Failed to add to cart')
    } finally {
      setIsAdding(false)
    }
  }

  return (
    <div className="bg-white rounded-lg shadow overflow-hidden">
      <Link href={`/shop/products/${product.id}`}>
        <div className="relative h-64">
          <Image
            src={product.image}
            alt={product.name}
            fill
            className="object-cover"
          />
        </div>
      </Link>

      <div className="p-4">
        <Link href={`/shop/products/${product.id}`}>
          <h3 className="font-semibold text-lg mb-2 hover:text-blue-600">
            {product.name}
          </h3>
        </Link>

        <p className="text-gray-600 text-sm mb-4">{product.description}</p>

        <div className="flex items-center justify-between">
          <span className="text-2xl font-bold">${product.price}</span>

          <button
            onClick={handleAddToCart}
            disabled={isAdding}
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
          >
            {isAdding ? 'Adding...' : 'Add to Cart'}
          </button>
        </div>
      </div>
    </div>
  )
}
```

---

## Summary

**Key Takeaways:**

1. **Default to Server Components** - Only use Client Components when needed
2. **Use async/await for data fetching** - Server Components can directly fetch data
3. **Leverage file-based routing** - Use special files (page, layout, loading, error)
4. **Implement proper caching** - Use cache strategies based on data freshness needs
5. **Separate concerns** - Server state vs Client state
6. **Use Server Actions** - For form submissions and mutations
7. **Optimize images** - Always use next/image component
8. **Handle loading and errors** - Use loading.tsx and error.tsx
9. **Type everything** - Use TypeScript for type safety
10. **Think about SEO** - Use Metadata API for all pages

**Performance Checklist:**
- ✅ Use Server Components by default
- ✅ Implement proper caching strategies
- ✅ Use Image component for all images
- ✅ Lazy load heavy components with dynamic()
- ✅ Use Suspense for streaming
- ✅ Implement ISR for semi-static content
- ✅ Optimize fonts with next/font

**Best Practices Checklist:**
- ✅ Use TypeScript for type safety
- ✅ Implement error boundaries (error.tsx)
- ✅ Add loading states (loading.tsx)
- ✅ Use Server Actions for mutations
- ✅ Validate forms with Zod
- ✅ Handle authentication with middleware
- ✅ Use proper metadata for SEO
- ✅ Test on multiple devices (responsive)

This guide covers the essential patterns for building production-ready Next.js applications with the App Router. Refer to specific sections as needed for implementation details.
