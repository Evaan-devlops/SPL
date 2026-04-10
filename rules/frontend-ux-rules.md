# Frontend UX Rules

Applies to frontend development only. Do not apply to backend or tests.
Works alongside `rules/http-layer-rules.md`, `rules/zustand-rules.md`, and `rules/tailwind-rules.md`.

---

## 1. Lazy loading and code-splitting

### What to lazy load

```typescript
// Lazy load — heavier, infrequent, or secondary UI
const Sidebar        = lazy(() => import('@/components/Sidebar'))
const MarkdownRenderer = lazy(() => import('@/components/MarkdownRenderer'))
const AnalyticsPanel = lazy(() => import('@/features/analytics/AnalyticsPanel'))
const SettingsModal  = lazy(() => import('@/features/settings/SettingsModal'))
const AdminTools     = lazy(() => import('@/features/admin/AdminTools'))
```

### What NOT to lazy load

- Tiny, always-visible components (buttons, inputs, icons, nav links)
- Components on the primary interaction path (main chat input, message list)
- Components that render immediately on first paint

### Suspense fallback rules

Every `lazy()` import must be wrapped in `<Suspense>` with a meaningful fallback:

```typescript
// Match the fallback to the layout size of what is loading
<Suspense fallback={<SidebarSkeleton />}>
  <Sidebar />
</Suspense>

<Suspense fallback={<PanelPlaceholder height={400} />}>
  <AnalyticsPanel />
</Suspense>

<Suspense fallback={null}>   {/* Only for truly invisible components */}
  <AdminTools />
</Suspense>
```

- Use lightweight skeletons or shell placeholders — not spinners covering the whole page.
- Fallback must match the approximate layout size of the loaded component — no layout jumps.
- Keep lazy boundaries at meaningful UI seams (a panel, a modal, a sidebar) — not on every small component.

### Verification

After implementation, verify code-splitting is working:
```bash
npm run build
# Check dist/ — lazy components should appear as separate chunk files
```

---

## 2. Streaming chat UX

Transport and parsing belong in the HTTP/API layer (see `http-layer-rules.md`).
This rule governs the full UX model in the store and UI layer.

### Required UX elements

| Element | Description |
|---------|-------------|
| Optimistic placeholder | Insert assistant message immediately on send — before stream arrives |
| Streaming flag | `isStreaming: boolean` in store — drives UI state |
| Cancel action | User can stop the stream mid-generation |
| Auto-scroll | Scroll to bottom as chunks arrive; pause if user scrolls up manually |
| Finalization | Replace optimistic placeholder with confirmed server data when stream ends |
| Unexpected end | If stream ends without completion, show partial content + non-alarming notice |
| Failure fallback | If stream fails entirely, remove placeholder, show user-safe error |
| Retry / rephrase | Offer retry on failure where UX calls for it |

### State machine

Model streaming as an explicit state machine in the store:

```
idle → pending → streaming → done
                           ↘ error      (API failure — remove placeholder, show error)
                           ↘ cancelled  (user stopped — keep partial content if any)
                           ↘ truncated  (stream ended unexpectedly — show what arrived)
```

### Optimistic → confirmed reconciliation

```
1. User sends → insert temp user message + temp assistant placeholder immediately
2. API call returns { ok: true, data: { chunks, cancel, userMsgId, assistantMsgId } }
3. Replace temp IDs with server-confirmed IDs (server confirms IDs on stream open)
4. Stream chunks into assistant message content
5. On stream end → mark message as finalized, clear streaming state
6. On failure → remove placeholder, set error message in store
7. On cancel → keep partial content if any, mark as cancelled, clear streaming state
```

### Auto-scroll rules

```typescript
// Scroll to bottom when new chunks arrive — unless user has scrolled up
// Use a ref on the message container
const isUserScrolled = useRef(false)

// On chunk: if !isUserScrolled → scrollToBottom()
// On user scroll up: set isUserScrolled = true
// On user scroll to bottom: set isUserScrolled = false
// On new message send: always scrollToBottom(), reset isUserScrolled = false
```

### What must never happen

- Aborted or partial streams must not leave broken placeholder messages in the UI.
- Streaming state must not persist after stream ends or fails — always clear `isStreaming`.
- Do not build `EventSource`, `ReadableStream` reader, or abort logic in the store or component.

---

## 3. Centralized transient error presentation

### One error surface — not scattered banners

Pick one surface for transient async errors and use it everywhere:

| Option | Use when |
|--------|----------|
| Toast region (bottom-right) | Non-blocking, short-lived errors |
| Top banner | Important errors requiring attention before proceeding |
| Bottom error bar | Persistent errors tied to the current view |

Implement it once. Use it everywhere. Do not create ad hoc inline error banners per component.

### Rules

- Error messages consumed by the error surface must already be user-safe strings (from `errors.ts` via the store).
- The error surface does not map status codes or format messages — it only displays what it receives.
- Errors must be dismissible where appropriate.
- Styling and copy must be consistent across all error types.
- Non-dismissible errors (network down, auth expired) may persist until resolved.

### Implementation pattern

```typescript
// ui.store.ts — transient error queue
type UIState = {
  toasts: Array<{ id: string; message: string; type: 'error' | 'info' | 'success' }>
  addToast: (message: string, type?: 'error' | 'info' | 'success') => void
  removeToast: (id: string) => void
}

// Domain stores push errors to UI store — not to their own error banners
if (!result.ok) {
  uiStore.getState().addToast(result.error.message, 'error')
  return
}

// One ToastRegion component mounted at app root — reads from ui.store
// <ToastRegion /> in App.tsx — nowhere else
```

### What must never happen

- Inline `{error && <div className="text-red-500">{error}</div>}` patterns scattered across 10 components.
- Multiple competing error surfaces on the same screen.
- Components formatting their own error messages from status codes.
- Errors silently swallowed with no user feedback.

---

## 4. Fake backend / dev mode

### Purpose

- Develop and demo the frontend before backend is ready.
- Run the frontend without any backend dependency.
- Test UI states (loading, empty, error, streaming) in isolation.

### Env flag

```
VITE_USE_FAKE_BACKEND=true   # in frontend/.env.development
```

Never commit `VITE_USE_FAKE_BACKEND=true` to shared `.env` files.
Add to `.env.example` with value `false` and a comment explaining its purpose.

### Architecture

```
src/
  lib/
    http/
      client.ts          — real HTTP client
  features/
    <feature>/
      api/
        <feature>Api.ts  — feature API (real)
        <feature>Api.fake.ts  — fake API returning sample data
        index.ts         — switches between real and fake based on env flag
```

```typescript
// src/features/chat/api/index.ts
import { env } from '@/lib/env'
import * as realApi from './chatApi'
import * as fakeApi from './chatApi.fake'

export const chatApi = env.VITE_USE_FAKE_BACKEND ? fakeApi : realApi
```

### Fake API rules

- Return the same type signature as the real API — same `ApiResult<T>` shape.
- Return believable sample data — not empty objects or `null` everywhere.
- Simulate realistic delays: `await sleep(300)` for fetches, `await sleep(100)` per chunk for streams.
- Support all important states: loading (via delay), empty (return `[]`), error (return `{ ok: false }`).
- Simulate streaming with a fake async iterator that yields chunks with delays.
- Keep fake logic simple — no business logic, just realistic data and timing.

```typescript
// chatApi.fake.ts
export async function streamMessage(chatId: string, content: string): Promise<ApiResult<StreamResult>> {
  await sleep(300)  // simulate network

  const response = 'This is a simulated response from the fake backend.'
  const words = response.split(' ')

  async function* fakeChunks(): AsyncIterable<string> {
    for (const word of words) {
      await sleep(80)
      yield word + ' '
    }
  }

  return {
    ok: true,
    data: {
      chunks: fakeChunks(),
      cancel: () => {},
      userMsgId: `fake-user-${Date.now()}`,
      assistantMsgId: `fake-asst-${Date.now()}`,
    },
  }
}
```

### What must never happen

- Fake logic inside real API modules via `if (import.meta.env.VITE_USE_FAKE_BACKEND)`.
- Fake mode accidentally running in production (guard in `env.ts` — only true in dev).
- Fake data that is too minimal to test real UI states meaningfully.

---

## Done criteria (frontend UX rules)

### Lazy loading
- [ ] Heavy/infrequent components use `React.lazy()` and `<Suspense>`
- [ ] Every lazy boundary has a meaningful fallback (skeleton or shell — no layout jumps)
- [ ] Primary interaction path components are NOT lazy loaded
- [ ] `npm run build` produces separate chunk files for lazy components

### Streaming chat UX (if app has AI/chat)
- [ ] Optimistic assistant placeholder inserted on send
- [ ] `isStreaming` flag drives UI (typing indicator, disabled send, cancel button)
- [ ] Cancel action clears streaming state and preserves any partial content
- [ ] Auto-scroll works; pauses when user scrolls up
- [ ] Stream failure removes placeholder and shows user-safe error
- [ ] No broken placeholder state after abort, cancel, or network failure

### Error presentation
- [ ] One shared error surface mounted at app root
- [ ] No inline ad hoc error banners scattered across components
- [ ] Error messages come from store/API layer — not formatted in components
- [ ] Errors dismissible where appropriate

### Fake backend (if implemented)
- [ ] Controlled by `VITE_USE_FAKE_BACKEND` env flag
- [ ] Fake modules in separate `*.fake.ts` files — no fake code in real API modules
- [ ] Same `ApiResult<T>` return shape as real API
- [ ] Simulates delay, empty state, error state, and streaming
- [ ] `VITE_USE_FAKE_BACKEND=false` in `.env.example` with explanation comment
