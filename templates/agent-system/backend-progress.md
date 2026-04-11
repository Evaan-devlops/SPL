# Backend Progress — [Application Name]

> **Backend sub-agent memory.** Read this at the start of every backend task.
> Do NOT read source files to orient — this file has everything you need.
> Open a source file only when you are about to edit it, or when a test fails unexpectedly.
> Update after every backend milestone.

---

## Backend Current State

> Post-compact restore block for backend context. Paste as first message when resuming.
> Update after every backend milestone. Keep under 35 lines.

**Last updated:** YYYY-MM-DD

```
BE-APP: [app name] — backend layer
BE-STACK: FastAPI + Python | DB: [SQLite/PostgreSQL/None] | ORM: [SQLAlchemy/None] | AI: [provider or None]
BE-URL: http://localhost:8000 | prefix: /api/v1

BE-MODULES DONE:
  - [auth]   → routers/auth.py + services/auth_service.py + schemas/auth.py
  - [health] → routers/health.py

BE-ACTIVE: [task description]
  Resume point: [last file written] — see Resume Point section below

BE-NEXT: [task]

BE-ENV:
  SECRET_KEY    = (required — JWT signing)
  DATABASE_URL  = (required — SQLAlchemy)
  OPENAI_API_KEY = (required if AI enabled)

BE-CONTRACTS EXPOSED (source of truth in root progress.md):
  POST /api/v1/auth/login   {email,password} → {access_token,token_type}
  GET  /api/v1/health       → {status:"ok"}

BE-PATTERNS:
  Routes     → thin handlers, delegate to services
  Services   → business logic only, no HTTP/DB boilerplate
  Schemas    → Pydantic at every route boundary
  Errors     → {detail: string} — raise AppError(status, msg) in services
  Config     → app/core/config.py only, no os.environ elsewhere
  DB session → Depends(get_db) injection, never direct
```

---

## Resume Point

> Precise location within the active task. Update whenever you stop mid-task.
> This eliminates the need to read any file to find where you left off.

**Active task:** Task [N] — [description]
**Last file written:** `backend/app/[path/to/file.py]`

**Done within this task:**
- [x] Created `backend/app/schemas/x.py` — XRequest, XResponse Pydantic models
- [x] Created `backend/app/services/x_service.py` — create(), get(), delete()

**Remaining:**
- [ ] Create `backend/app/routers/x.py` — POST /api/v1/x, GET /api/v1/x/{id}
- [ ] Register router in `backend/app/main.py`
- [ ] Add migration for x table

**Blockers:** [none / describe if any]

---

## File Map

> Every backend file, what it does, and its key exports.
> Update when files are added or removed. Use this — not directory exploration.
> Key exports tell you what `get_symbol` to run if you need the implementation.

```
backend/
  app/
    features/
      auth/
        router.py       — POST /api/v1/auth/login, /register, /refresh
        service.py      — login(), register(), create_token(), verify_token()
        schemas.py      — LoginRequest, RegisterRequest, TokenResponse
      health/
        router.py       — GET /api/v1/health → health()
      [feature]/
        router.py       — [list endpoints]
        service.py      — [list key functions]
        schemas.py      — [list key models]
        repository.py   — [list query functions, if DB feature]
        models.py       — [list domain dataclasses, if needed]
    api/
      router.py         — includes all feature routers with prefixes
      deps.py           — get_db(), get_current_user(), get_[feature]_service()
    core/
      config.py         — Settings(BaseSettings): all env vars; settings singleton
      logging.py        — configure_logging()
      errors.py         — global_exception_handler()
    db/
      session.py        — get_db(), SessionLocal, engine
    ai/
      providers/
        base.py         — AbstractLLMProvider (complete() / stream())
        openai.py       — OpenAIProvider
    main.py             — app, configure_logging(), CORS, include_router(), /health
  alembic/
    versions/           — one file per migration
    env.py              — alembic config
  alembic.ini
```

---

## Backend Pattern Index

> Backend-specific patterns. Locked in — follow without re-deriving.
> Run the `get_symbol` command when you need the actual implementation — do not read the whole file.

| Pattern | Rule | get_symbol command |
|---------|------|--------------------|
| Route handler | Thin: validate → call service → return. No logic in handler. | `get_symbol backend/app/features/auth/router.py login` |
| Service function | Business logic, catches provider errors, raises HTTPException | `get_symbol backend/app/features/auth/service.py login` |
| Settings access | `from app.core.config import settings` — nowhere else | `get_symbol backend/app/core/config.py Settings` |
| DB session injection | `db: Session = Depends(get_db)` — never create manually | `get_symbol backend/app/db/session.py get_db` |
| Dependency factory | Service constructed in deps.py, injected via Depends() | `get_symbol backend/app/api/deps.py get_[feature]_service` |
| Error shape | `raise AppError(status_code, "user-safe message")` in services → `{"detail": string}` | `get_symbol backend/app/core/errors.py AppError` |
| Provider interface | All LLM calls via AbstractLLMProvider — never SDK directly | `get_symbol backend/app/ai/providers/base.py AbstractLLMProvider` |

---

## DB Schema

> Current database tables and key columns.
> Update when migrations are added. Use this — not reading migration files.

| Table | Key columns | Notes |
|-------|-------------|-------|
| `users` | `id`, `email`, `hashed_password`, `created_at` | Auth table |
| `[table]` | `id`, `[field]`, `created_at` | [purpose] |

---

## Backend Dev Log

> One entry per completed backend milestone. Keep only last 3 entries.
> Move oldest to `progress-archive.md` when exceeding 3.

---

### [Module or Feature Name] — [YYYY-MM-DD]

**What was built:** One sentence.
**Files created/changed:** `path/file.py` — what it does
**Endpoints added:** `METHOD /api/v1/path` — description
**Migrations added:** [migration name — or "none"]
**Gaps / risks found:** [gap — or "none"]

---

<!-- Add next entry above this line. Move oldest to progress-archive.md when > 3 entries. -->
