// File: frontend/app/layout.tsx
// Description: Root layout for the Next.js application with Tailwind CSS, fonts, and metadata

import type { Metadata, Viewport } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
})

export const metadata: Metadata = {
  title: {
    default: 'StudyFlow - AI-Powered Student Productivity',
    template: '%s | StudyFlow',
  },
  description: 'Intelligent task management and scheduling for students with AI-powered insights',
  keywords: ['study', 'productivity', 'task management', 'AI', 'scheduling', 'students'],
  authors: [{ name: 'StudyFlow Team' }],
}

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  maximumScale: 5, // Allow zoom for accessibility
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} font-sans antialiased`}>
        {children}
      </body>
    </html>
  )
}
