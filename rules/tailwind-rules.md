# Tailwind Rules

Applies to every React + TypeScript + Tailwind frontend built with SPL.

---

## Core principles

- Keep Tailwind close to the component — styling lives where the component lives.
- Prefer composition over custom CSS.
- Use custom CSS only for true globals, resets, or patterns Tailwind cannot express cleanly.
- Optimize for readability first, then reuse, then compactness.
- Do not turn Tailwind into unstructured class spam.

---

## 1. Project structure

| Location | What goes there |
|----------|----------------|
| `tailwind.config.ts` | Minimal — only stable, reused design tokens |
| `src/styles/globals.css` | Very small — resets, base typography, CSS variables only |
| Components | Most styling lives here |
| `src/components/` | Reusable UI patterns extracted when repeated |

- Do not flood `globals.css` with utility overrides.
- Do not put layout/visual logic in `globals.css` that belongs in components.
- Extract repeated UI patterns into reusable components before creating custom classes.

---

## 2. Class ordering (consistent across all files)

Group classes in this order every time:

```
1. layout          (block, inline, flex, grid, hidden)
2. box model       (overflow, box-sizing)
3. flex/grid       (flex-col, items-center, gap-*, grid-cols-*)
4. size            (w-*, h-*, min-*, max-*)
5. spacing         (p-*, m-*)
6. border          (border, rounded-*, ring-*)
7. background      (bg-*, from-*, to-*)
8. typography      (text-*, font-*, leading-*, tracking-*)
9. effects         (shadow-*, opacity-*)
10. transitions    (transition, duration-*, ease-*)
11. state          (hover:, focus:, active:, disabled:, group-hover:)
12. responsive     (sm:, md:, lg:, xl:)
```

---

## 3. Conditional classes

Use a `cn()` helper (clsx + tailwind-merge) for conditional class logic. No nested ternaries inside `className`.

```typescript
// BAD — unreadable
className={`px-4 py-2 ${isActive ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-700'} ${disabled ? 'opacity-50 cursor-not-allowed' : 'hover:bg-blue-600'}`}

// GOOD — cn() helper
className={cn(
  'px-4 py-2 rounded-lg transition-colors',
  isActive ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-700',
  disabled && 'opacity-50 cursor-not-allowed pointer-events-none',
  !disabled && 'hover:bg-blue-600'
)}
```

---

## 4. Extraction rules

| When | Extract to |
|------|-----------|
| Same long class pattern appears 2+ times | Local constant or shared component |
| Only a few visual modes differ | Variant map (`const variants = { primary: '...', ghost: '...' }`) |
| Structure and styling repeat together | Reusable component |
| One-off UI that appears once | Leave inline — no premature abstraction |

```typescript
// Variant map — when only visual mode changes
const buttonVariants = {
  primary: 'bg-blue-600 text-white hover:bg-blue-700',
  ghost:   'bg-transparent text-gray-700 hover:bg-gray-100',
  danger:  'bg-red-600 text-white hover:bg-red-700',
} as const

// Local constant — when the same bundle repeats
const cardBase = 'rounded-xl border border-gray-200 bg-white shadow-sm p-4'
```

---

## 5. Design tokens

Use `tailwind.config.ts` theme tokens only for stable, reused primitives:

```typescript
theme: {
  extend: {
    colors: { brand: { 500: '#3B82F6', 600: '#2563EB' } },
    fontFamily: { sans: ['Inter', 'sans-serif'] },
    borderRadius: { card: '12px' },
  }
}
```

- Do not add one-off values to the config.
- Use arbitrary values (`rounded-[34px]`) only for specific visual identity or layout needs.
- If the same arbitrary value appears 3+ times, promote it to a token.

---

## 6. Responsive rules

- Design mobile-first. Base classes are mobile. `sm:`, `md:`, `lg:` are overrides.
- Add breakpoints only when layout actually changes at that breakpoint.
- Keep responsive modifiers next to their base class — not scattered.
- If responsiveness becomes complex, split into smaller components.

```typescript
// GOOD — responsive modifiers close to base
className="flex flex-col md:flex-row gap-4 md:gap-8"

// BAD — responsive logic spread across many separate strings
```

---

## 7. State styling

Use Tailwind state utilities directly — do not toggle classes via JS when Tailwind can handle it:

```typescript
// Prefer
className="bg-white hover:bg-gray-50 focus-visible:ring-2 disabled:opacity-50 disabled:pointer-events-none"

// Over manually adding/removing classes in JS
```

- Always include visible focus states (`focus-visible:ring-2 focus-visible:ring-blue-500`) on interactive elements.
- Disabled states must look disabled and block all affordance.
- Use `group` / `group-hover:` for parent-triggered child styling.
- Use `aria-*` and `data-*` variants for semantic state styling.

---

## 8. Accessibility

- Never remove focus styling without replacing it with a visible alternative.
- Ensure sufficient color contrast (WCAG AA minimum).
- Do not rely on color alone to communicate important state — use icons or labels too.
- Add `motion-reduce:` fallbacks for all non-essential animations.
- Use spacing and typography to support readability, not just aesthetics.

---

## 9. Animation

- Use motion sparingly and intentionally — not everywhere.
- Keep durations consistent across the app (e.g., `duration-150` for micro-interactions, `duration-300` for larger transitions).
- Always add `motion-reduce:transition-none` for non-essential transitions.
- Avoid expensive effects (`backdrop-blur`, large `shadow`) on many nodes simultaneously.

```typescript
className="transition-colors duration-150 motion-reduce:transition-none"
```

---

## 10. Typography

- Use a deliberate type scale — do not use random `text-*` sizes across the app.
- Standardize heading and body patterns into reusable components (`<Heading>`, `<Body>`).
- Keep `leading-*` and `tracking-*` consistent per text style.
- If a text style repeats, standardize it — do not copy-paste slightly different variants.

---

## 11. Performance

- Keep `content` paths in `tailwind.config.ts` accurate so Tailwind only scans needed files.
- Never build class names via string interpolation — Tailwind cannot detect them statically:

```typescript
// BAD — Tailwind cannot detect this at build time
className={`bg-${color}-500`}

// GOOD — explicit, statically detectable
const colorMap = { blue: 'bg-blue-500', red: 'bg-red-500' }
className={colorMap[color]}
```

- Avoid large `safelist` entries unless dynamically generated classes are unavoidable.

---

## 12. When to use custom CSS

Use custom CSS only for:
- App-wide resets and base styles (`globals.css`)
- Third-party library overrides
- Complex keyframe animations
- CSS variables / design tokens exposed for JS access
- Browser-specific hacks

Do not use custom CSS because a class string looks long.

---

## 13. Anti-patterns (blockers)

- [ ] Huge unreadable inline class blobs with no extraction
- [ ] Nested ternaries inside `className`
- [ ] Dynamic class names via string interpolation (`bg-${x}-500`)
- [ ] Massive `globals.css` with layout/component styles
- [ ] Overusing arbitrary values for non-identity spacing or radii
- [ ] Inconsistent spacing, radius, and shadow usage across similar components
- [ ] Copy-pasting slightly different versions of the same card/button/panel
- [ ] Missing focus states on interactive elements
- [ ] Animations without `motion-reduce:` fallbacks

---

## 14. Done criteria

- [ ] Class order consistent (layout → box → flex/grid → size → spacing → border → bg → type → effects → transitions → state → responsive)
- [ ] Conditional classes use `cn()` — no nested ternaries in `className`
- [ ] Same class pattern appearing 2+ times is extracted (constant, variant map, or component)
- [ ] No dynamic class name interpolation (`bg-${x}-500`)
- [ ] `tailwind.config.ts` has only stable, reused tokens — no one-offs
- [ ] `globals.css` contains only resets, base styles, and CSS variables
- [ ] All interactive elements have visible focus states
- [ ] Animations have `motion-reduce:` fallbacks
- [ ] Mobile-first — breakpoints only where layout actually changes
