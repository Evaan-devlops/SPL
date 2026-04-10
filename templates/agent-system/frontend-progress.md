# Frontend Progress — [Application Name]

> **Frontend sub-agent memory.** Read this at the start of every frontend task.
> Do NOT read source files to orient — this file has everything you need.
> Open a source file only when you are about to edit it, or when a test fails unexpectedly.
> Update after every frontend milestone.

---

## Frontend Current State

> Post-compact restore block for frontend context. Paste as first message when resuming.
> Update after every frontend milestone. Keep under 35 lines.

**Last updated:** YYYY-MM-DD

```
FE-APP: [app name] — frontend layer
FE-STACK: React + TypeScript + Vite + Tailwind | React Query for server state
FE-API-BASE: http://localhost:8000/api/v1

FE-PAGES DONE:
  - [Login]     → frontend/src/pages/Login.tsx + hooks/useAuth.ts + api/authApi.ts
  - [Dashboard] → frontend/src/pages/Dashboard.tsx + hooks/useDashboard.ts

FE-COMPONENTS DONE:
  - [Spinner]       → frontend/src/components/Spinner.tsx
  - [ErrorMessage]  → frontend/src/components/ErrorMessage.tsx

FE-ACTIVE: [task description]
  Resume point: [last file written] — see Resume Point section below

FE-NEXT: [task]

FE-ENV:
  VITE_API_URL  = http://localhost:8000
  VITE_APP_NAME = [name]

FE-CONTRACTS CONSUMING (from root progress.md):
  POST /api/v1/auth/login  {email,password} → {access_token,token_type}
  GET  /api/v1/health      → {status:"ok"}

FE-PATTERNS:
  API calls  → src/api/[feature]Api.ts only (never inline fetch)
  Logic      → src/hooks/use[Feature].ts (never in components)
  Env access → src/lib/env.ts only
  States     → loading + error + empty required in every component
  Types      → strict TS, no any, all props typed
```

---

## Resume Point

> Precise location within the active task. Update whenever you stop mid-task.
> This eliminates the need to read any file to find where you left off.

**Active task:** Task [N] — [description]
**Last file written:** `frontend/src/[path/to/file.tsx]`

**Done within this task:**
- [x] Created `frontend/src/pages/X.tsx` — page shell with loading/error/empty states
- [x] Created `frontend/src/hooks/useX.ts` — React Query hook wired to api/xApi.ts

**Remaining:**
- [ ] Create `frontend/src/api/xApi.ts` — typed API call for POST /api/v1/x
- [ ] Add X page to router in `frontend/src/App.tsx`
- [ ] Write component tests for X page

**Blockers:** [none / describe if any]

---

## File Map

> Every frontend file, what it does, and its key exports.
> Update when files are added or removed. Use this — not directory exploration.
> Key exports tell you what `get_symbol` to run if you need the implementation.

```
frontend/
  src/
    lib/
      http/
        client.ts         — request<T>(), ApiResult<T> type
        errors.ts         — getErrorMessage(), ERROR_MAP
      env.ts              — env object (typed VITE_ wrapper)
    features/
      auth/
        api/
          authApi.ts      — login(), register(), logout()
          authApi.fake.ts — fake versions with simulated delay
          index.ts        — exports real or fake based on env flag
        auth.store.ts     — useAuthStore: user, isLoading, error, login(), logout()
        schemas.ts        — LoginRequest, RegisterRequest, TokenResponse (zod)
      [feature]/
        api/
          [feature]Api.ts — [list key function names]
        [feature].store.ts — [list key state + actions]
        schemas.ts         — [list key types]
    pages/
      Login.tsx           — login page, uses useAuthStore
      Dashboard.tsx       — dashboard page, uses use[Feature]Store
    components/
      Spinner.tsx         — props: { size?: 'sm'|'md'|'lg' }
      ErrorMessage.tsx    — props: { message: string }
      EmptyState.tsx      — props: { label: string }
      ToastRegion.tsx     — reads ui.store toasts, renders at app root
    stores/
      ui.store.ts         — useUIStore: toasts[], addToast(), removeToast()
    App.tsx               — router setup, route definitions, ToastRegion mount
    main.tsx              — entry point, QueryClient provider
```

---

## Frontend Pattern Index

> Frontend-specific patterns. Locked in — follow without re-deriving.
> Run the `get_symbol` command when you need the actual implementation — do not read the whole file.

| Pattern | Rule | get_symbol command |
|---------|------|--------------------|
| HTTP request | `request<T>()` in client.ts — sole fetch caller, never throws | `get_symbol src/lib/http/client.ts request` |
| Error message | Always from `getErrorMessage()` — never hardcoded | `get_symbol src/lib/http/errors.ts getErrorMessage` |
| Env access | `env` object from `env.ts` — never `import.meta.env` directly | `get_symbol src/lib/env.ts env` |
| Feature API module | One file per feature, returns `ApiResult<T>` | `get_symbol src/features/[feature]/api/[feature]Api.ts [fn]` |
| Store action pattern | set loading → call API → if !ok set error → if ok set state | `get_symbol src/features/[feature]/[feature].store.ts [action]` |
| UI error display | `addToast()` in ui.store — never inline error divs in components | `get_symbol src/stores/ui.store.ts addToast` |
| Component states | Every component: loading → error → empty → data | `get_symbol src/pages/Dashboard.tsx Dashboard` |

---

## Frontend Dev Log

> One entry per completed frontend milestone. Keep only last 3 entries.
> Move oldest to `progress-archive.md` when exceeding 3.

---

### [Page or Feature Name] — [YYYY-MM-DD]

**What was built:** One sentence.
**Files created/changed:** `path/file.tsx` — what it does
**Contracts consumed:** [endpoint used]
**Gaps / risks found:** [gap — or "none"]

---

<!-- Add next entry above this line. Move oldest to progress-archive.md when > 3 entries. -->
