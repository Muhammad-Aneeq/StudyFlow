# Install Required Dependencies for AI Strategist

## Quick Setup

The AI Strategist feature requires two additional Radix UI packages for the Progress and Tooltip components.

### Install Commands

**Using npm:**
```bash
cd frontend
npm install @radix-ui/react-progress@^1.1.0 @radix-ui/react-tooltip@^1.1.0
```

**Using pnpm:**
```bash
cd frontend
pnpm add @radix-ui/react-progress@^1.1.0 @radix-ui/react-tooltip@^1.1.0
```

**Using yarn:**
```bash
cd frontend
yarn add @radix-ui/react-progress@^1.1.0 @radix-ui/react-tooltip@^1.1.0
```

### Verify Installation

After installation, verify the packages are in `package.json`:

```json
"dependencies": {
  "@radix-ui/react-progress": "^1.1.0",
  "@radix-ui/react-tooltip": "^1.1.0",
  // ... other dependencies
}
```

### Run Tests

```bash
npm run type-check    # TypeScript validation
npm test              # Run unit tests
npm run dev           # Start development server
```

### Troubleshooting

**If you get peer dependency warnings:**
- These are usually safe to ignore with Radix UI packages
- They use the same React version as your project

**If TypeScript errors occur:**
- Ensure TypeScript version is >=5.0
- Run `npm run type-check` to see specific errors

**If components don't render:**
- Check browser console for errors
- Verify all imports are correct
- Ensure components are wrapped in proper providers (TooltipProvider)

## What These Packages Do

### @radix-ui/react-progress
Provides accessible progress bar component used for:
- Overall priority score visualization
- Individual factor score bars
- Visual percentage indicators

### @radix-ui/react-tooltip
Provides accessible tooltip component used for:
- Factor explanations (hover over factor names)
- Contextual help text
- Additional information without cluttering UI

Both packages are part of Radix UI's unstyled, accessible component library that integrates seamlessly with Tailwind CSS.
