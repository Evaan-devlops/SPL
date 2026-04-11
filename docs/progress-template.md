# Progress — [Application Name]

> **Orchestrator memory.** This file is read by the main/root agent only.
> Sub-agents read their own `progress.md` inside their folder (frontend/, backend/, tests/).
> After `/compact` or a new session, read this file — not source code — to restore full context.
> Stale = lost context. Current = zero file exploration needed.

---

## Current State

> **This section IS the post-compact restore block.**
> Paste it as the first message after `/compact` or at any new session start.
> Update after every feature milestone. Keep under 40 lines.

**Last updated:** YYYY-MM-DD | **Milestones since /compact:** 0

```
APP: [name] — [one sentence: what it does]
STACK: FastAPI (backend/) + React/TS/Vite/Tailwind (frontend/) | DB: [type or None] | AI: [type or None] | Auth: [type]
PORTS: BE=http://localhost:8000 | FE=http://localhost:5173 | prefix=/api/v1

FEATURES DONE:
  - [feature 1] — BE ✓ FE ✓ tests ✓
  - [feature 2] — BE ✓ FE ✓ tests ✓

ACTIVE: Task [N] — [feature name]
  Orchestrator resume: [what has been delegated, what remains to delegate]
  BE status:    [done / in-progress / not started] — see backend/progress.md
  FE status:    [done / in-progress / not started] — see frontend/progress.md
  Tests status: [done / in-progress / not started] — see tests/progress.md

NEXT: Task [N+1] — [description]
      Task [N+2] — [description]

KEY DECISIONS: [decision — reason] | [decision — reason]
GAPS: [gap1] | [gap2]
MILESTONES SINCE /compact: 0  ← at 3: update all progress.md files fully, print compact block, STOP and wait for /compact
```

---

## API Contracts

> Single source of truth for contracts between frontend and backend.
> Frontend and backend agents read this from root progress.md before touching any contract code.
> Add a row when a new endpoint is defined. Update when shape changes.

| Method | Path | Request body | Response body | Auth required | Status |
|--------|------|-------------|---------------|---------------|--------|
| GET | `/api/v1/health` | — | `{status: "ok"}` | No | Done |
| POST | `/api/v1/auth/login` | `{email, password}` | `{access_token, token_type}` | No | Done |

**Standard error shape (all endpoints):** `{detail: string}`

---

## Decision Log

> Architectural and cross-cutting decisions. Locked — do not re-discuss.
> Add a row when any non-obvious cross-layer choice is made.
> Layer-specific decisions go in the relevant sub-agent's progress.md.

| Decision | Rationale | Date | Layers affected |
|----------|-----------|------|-----------------|
| [e.g. JWT in httpOnly cookie] | XSS prevention | YYYY-MM-DD | BE + FE |
| [e.g. Standard error shape] | Consistent FE error handling | YYYY-MM-DD | BE + FE |
| [e.g. Provider abstraction layer] | Swap LLM without touching routes | YYYY-MM-DD | BE |

---

## Module Map

> Cross-cutting dependency graph. Shows how layers connect at the boundary.
> Does not duplicate internal detail — that lives in each sub-agent's progress.md.

```
frontend/src/api/[feature]Api.ts  ──HTTP──▶  backend/app/routers/[feature].py
                                                 └──▶ services/[feature]_service.py
                                                 └──▶ schemas/[feature].py

Shared boundary: API contracts table above.
Internal frontend detail: see frontend/progress.md → File Map
Internal backend detail:  see backend/progress.md → File Map
```

---

## Env Registry

> All environment variables across the project.
> Update when a new var is introduced. Never read .env files to find this — it's here.

| Variable | Scope | Description | Required |
|----------|-------|-------------|----------|
| `SECRET_KEY` | BE | JWT signing key | Yes |
| `DATABASE_URL` | BE | SQLAlchemy connection string | Yes |
| `OPENAI_API_KEY` | BE | LLM provider key | If AI enabled |
| `VITE_API_URL` | FE | Backend base URL | Yes |
| `VITE_APP_NAME` | FE | App display name | No |

---

## Pattern Index

> Cross-layer patterns. One line each — no code blocks.
> Layer-specific patterns live in each sub-agent's progress.md.
> Run the `get_symbol` command when you need the actual implementation.

| Pattern | Rule | get_symbol command |
|---------|------|--------------------|
| API error shape | Always `{detail: string}` — plain string, no stack traces | `get_symbol backend/app/core/errors.py global_exception_handler` |
| API prefix | All endpoints under `/api/v1/` — set once in main.py | `get_symbol backend/app/main.py app` |
| Env access (BE) | Only via `app/core/config.py` Settings — no os.getenv() | `get_symbol backend/app/core/config.py Settings` |
| Env access (FE) | Only via `src/lib/env.ts` — no import.meta.env directly | `get_symbol frontend/src/lib/env.ts env` |
| HTTP client | `request<T>()` in client.ts — sole fetch caller | `get_symbol frontend/src/lib/http/client.ts request` |
| Contract sync | FE api/ calls must match API Contracts table exactly | see API Contracts section above |

---

## Development Log

> One entry per completed **feature** (not per task, not per file).
> Keep only the last 3 entries here. On the 4th entry, move the oldest to `progress-archive.md`.

---

### [Feature Name] — [YYYY-MM-DD]

**What was built:** One sentence.
**Tasks completed:** Task N (BE), Task N+1 (FE), Task N+2 (tests)
**New contracts added:** [endpoint — or "none"]
**Decisions made:** [decision — or "none"] → also added to Decision Log above
**Gaps / risks:** [gap — or "none"]

---

<!-- Add next feature entry above this line. Move oldest to progress-archive.md when > 3 entries. -->
