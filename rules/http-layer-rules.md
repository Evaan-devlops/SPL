# HTTP Layer Rules

Applies to every React + TypeScript frontend built with SPL.
These rules are non-negotiable. Enforce before marking any frontend task done.

---

## 1. One HTTP client — no exceptions

- `src/lib/http/client.ts` is the **only** file allowed to call `fetch()`.
- No `fetch()` in components, hooks, stores, or feature API modules.
- No `axios`, `ky`, or other HTTP libraries unless already established in the repo.
- Violation: any direct `fetch()` call outside `client.ts` is a blocker.

---

## 2. File structure

```
src/
  lib/
    http/
      client.ts      — request<T>() and requestStream(), the only fetch callers
      errors.ts      — ApiError type, status→message map, error extraction
      index.ts       — re-exports: { request, requestStream, ApiError }
  features/
    <feature>/
      api/
        <feature>Api.ts   — feature-specific typed calls, uses request() only
        schemas.ts         — zod schemas or type guards for response validation
```

---

## 3. Return shape — never throw

`request<T>()` must return one of:

```typescript
{ ok: true;  data: T }
{ ok: false; error: { status: number; message: string; details?: unknown } }
```

- Never throw from `request()` or feature API functions.
- Never let JSON parse errors or empty responses reach the UI.
- Treat HTTP 204 as `{ ok: true, data: undefined }`.
- Read the response body exactly once.
- Check `res.ok` explicitly — do not rely on thrown fetch errors.

---

## 4. Feature API modules

- Each feature owns `src/features/<feature>/api/<feature>Api.ts`.
- Feature API functions call `request()` from `src/lib/http` — nothing else.
- **Response validation happens here**, not in components or hooks.
- If the backend response shape is wrong: return `{ ok: false, error: {...} }` — never pass malformed data upstream.
- Use **zod** if already in the project; otherwise use type guard functions in `schemas.ts`.
- API functions return fully validated, typed results only.

---

## 5. Error handling location

- All error copy (user-facing messages by status code) lives in `errors.ts`.
- All backend error-message extraction logic lives in `errors.ts`.
- Abort/cancellation errors are detected and typed separately from server/network failures.
- UI code never maps status codes to messages. It reads `error.message` only.

---

## 6. UI layer contract

Stores, hooks, and components:

**Must handle:**
- Loading state
- Domain behavior
- Rendering
- User feedback (toasts, error messages)

**Must not handle:**
- Raw fetch mechanics
- JSON parsing
- Response shape validation
- HTTP error mapping
- Repeated `if (!result.ok || !result.data)` checks beyond the first call site

---

## 7. Request body normalization

`client.ts` must handle all body types correctly:

| Body type | Action |
|-----------|--------|
| Plain object, array, boolean, number, null | `JSON.stringify`, set `Content-Type: application/json` |
| `FormData`, `Blob`, `URLSearchParams`, `string`, `ReadableStream` | Pass through as-is, do NOT set Content-Type |

---

## 8. Cancellation and timeout

- `request()` accepts an external `AbortSignal`.
- Internally merges external signal with an internal `AbortController`.
- Fixed timeout for normal requests (default: configurable via env or constant).
- `requestStream()` supports optional idle timeout.

---

## 9. Streaming (when app uses SSE or chat streaming)

- `requestStream()` handles SSE and plain text streams.
- Returns an async iterator of string chunks.
- Exposes `cancel()`.
- Abort and end-of-stream handling is predictable and tested.

---

## 10. Base URL

- Configurable via `VITE_API_URL` env var (accessed only through `src/lib/env.ts`).
- Absolute URLs passed directly — no base URL prepended.
- Same-origin requests work without configuration.

---

## 11. Migration rule

When working on a repo that has existing API calls:

1. Find all `fetch()` call sites.
2. Migrate each to `request()` via the feature's API module.
3. Remove all duplicated request/error logic.
4. Verify behaviour is unchanged unless fixing a bug.
5. After migration: zero `fetch()` calls outside `client.ts`.

---

## 12. Done criteria for HTTP layer

Before marking any frontend task done, verify:

- [ ] No `fetch()` outside `src/lib/http/client.ts`
- [ ] `request<T>()` returns `{ok, data}` or `{ok, error}` — never throws
- [ ] Feature API module exists for every new endpoint consumed
- [ ] Response validated in API layer — not in component or hook
- [ ] Error messages come from `errors.ts` — not hardcoded in UI
- [ ] Cancellation and timeout wired in `client.ts`
- [ ] Body normalization handles all types correctly
- [ ] TypeScript strict — no `any` in HTTP layer
