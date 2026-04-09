# UI Rules

1. Tailwind structure
- Keep global design tokens in `src/styles/`.
- Use Tailwind utility classes for layout and spacing.
- Use shared component wrappers for repeated UI patterns.

2. Reusable UI patterns
- Extract repeated buttons/cards/inputs into `src/components/`.
- Keep feature-specific UI in `src/features/<feature>/`.

3. Global styles approach
- Keep a single global stylesheet (`src/styles/globals.css`) for resets, variables, and base typography.
- Avoid scattered global CSS overrides.

4. Loading/empty/error states
- Every async UI path must define:
  - loading state
  - empty state
  - error state

5. Accessibility basics
- Use semantic HTML elements.
- Ensure keyboard focus visibility.
- Add `aria-label` or associated labels for controls when needed.
- Maintain adequate color contrast.

6. Avoid giant duplicated class strings
- If the same class composition appears repeatedly, create a reusable component or style helper.
