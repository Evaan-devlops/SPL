# Done Criteria

A task is done only when all applicable checks pass:

1. Frontend UX compliance (frontend tasks — applies where relevant)
- Lazy loading: heavy/infrequent components use `React.lazy()` + `<Suspense>` with layout-matched fallbacks.
- Streaming UX: optimistic placeholder, streaming flag, cancel, auto-scroll, finalization, no broken state on abort.
- Error presentation: one shared surface at app root, no inline scattered error banners.
- Fake backend: `VITE_USE_FAKE_BACKEND` flag, fake code in `*.fake.ts` only, same `ApiResult<T>` shape.
- Password fields: all use `<PasswordInput>` component (eye icon toggle, `type="button"`, `aria-label`, `pr-11`) — no bare `<input type="password">`.

2. Tailwind compliance (frontend tasks)
- Conditional classes use `cn()` — no nested ternaries in `className`.
- No dynamic class interpolation (`bg-${x}-500`) — variant maps used instead.
- Same class pattern appearing 2+ times is extracted.
- `globals.css` contains only resets, base styles, CSS variables.
- All interactive elements have visible `focus-visible:` states.
- Animations have `motion-reduce:` fallbacks.

3. HTTP + Zustand layer compliance (frontend tasks)
- No `fetch()` calls outside `src/lib/http/client.ts`.
  → Verify: `search_text "fetch("` — result must appear only in `src/lib/http/client.ts` and test files.
- Feature API module exists for every endpoint consumed (`src/features/<feature>/api/`).
- `request<T>()` returns `{ok, data}` or `{ok, error}` — never throws.
- Response validated in API layer (`schemas.ts`) — not in hook, store, or component.
- Error messages sourced from `src/lib/http/errors.ts` — not hardcoded in UI or stores.
- No `fetch()`, JSON parsing, or shape validation in any Zustand store.
- Domain state in `feature.store.ts`, UI state in `ui.store.ts` — not mixed.
- Collections normalized by id — no deeply nested arrays. Structure: `Record<id, item>` not `Array<{id,...}>`.
  → Verify: check store state type definition for any collection field.
- Pure helper functions extracted outside store body.
- Streaming modeled as explicit state machine.
- Optimistic state reconciled with server-confirmed state after stream opens.
- Components use narrow selectors — no whole-store subscriptions.
  → Verify: `search_symbols useXxxStore` — every call must have a selector `(s) => s.field`, not `(s) => s`.
- `tsc --noEmit` passes.

4a. Backend architecture compliance — FastAPI/Python (applies where relevant)
- `main.py` contains only: app creation, logging setup, middleware, router mount, health endpoint.
- No `os.getenv()` outside `app/core/config.py`.
- All response models defined as Pydantic schemas — no raw dicts returned from routes.
- All routes have `response_model=` for output validation.
- Route handlers are truly thin: input validation = Pydantic only — no `if` checks in handlers.
- Business logic in services — none in route handlers.
- Services never call another feature's service — shared logic in `app/core/` helpers.
- Provider/integration errors caught in services, converted to `HTTPException` with user-safe messages.
- No raw provider errors or stack traces in API responses.
- No empty `except` blocks — every catch logs, returns an error, or re-raises.
- Logging uses correct levels (INFO normal events, WARNING recoverable, ERROR failures with exc_info=True). Never logs passwords/tokens/PII.
- Streaming uses typed event models (`start`, `delta`, `final`, `error`).
- File writes use temp-file-then-rename pattern.
- Background tasks prevent duplicate concurrent runs.
- Password hashing uses `bcrypt` directly (`bcrypt.hashpw`/`bcrypt.checkpw`) — **no passlib**.
- `requirements.txt` has `bcrypt>=3.2.0` with no `passlib` entry.
- Password schema: `max_length=72`, `field_validator` enforcing letter + digit + special char.
- Dev `.env` sets `DEBUG=True` and `ENV=development` so 500 errors show the real exception.
- Three exception handlers registered in `main.py`: `RequestValidationError` → flat string, `AppError` → JSON, `Exception` → DEBUG-aware catch-all.
- `CORS_ORIGINS` set via env — never `allow_origins=["*"]` in production.
- Required secrets have no default in `Settings` — startup fails fast if missing.

4b. Backend architecture compliance — Fastify/Bun/TypeScript (applies where relevant)
- No `process.env` outside `src/config/config.ts`.
- Config validated with Zod at startup — missing required vars crash with a clear message.
- `buildServer` is a factory function — not a module-level Fastify singleton.
- All routes have `schema: { response: { 200: ... } }` — no untyped responses.
- Route handlers are thin: parse input → call service → `return reply.send(result)`. No business logic.
- No `try/catch` in handlers — `setErrorHandler` handles all errors globally.
- Services catch repo/external errors, log with structured pino fields, throw `AppError`.
- Repositories use postgres.js tagged template literals exclusively — no string concatenation.
- No empty `catch` blocks — every catch logs, throws AppError, or re-throws.
- pino only — no `console.log`, `console.error`, or `console.warn` anywhere.
- Logging never includes tokens, passwords, or PII.
- Workers receive `AbortSignal` — no `process.exit()` inside workers.
- WebSocket hub cleans up closed clients on the `close` event.
- Dev `.env` has `ENV=development` — error-handler returns real message in development, generic message in production.
- Error shape: `{ "error": string, "code"?: string }` — consistent across all routes.
- `bun run typecheck` (tsc --noEmit) passes with zero errors.
- `bun test` passes with zero failures.

5. Performance compliance (backend tasks with DB queries or LLM calls)
- No DB queries inside loops — relationships loaded with `selectinload`/`joinedload`.
- LLM calls batched where provider supports it; responses always streamed.
- `max_tokens` set explicitly on every LLM call; token usage logged.
- Embeddings cached — no re-embedding of existing content.
- Frontend: debounce on user-input-triggered API calls (≥300ms).
- RAG: `top_k` bounded; prompt caching enabled for static system prompts.

6. Security compliance (backend tasks with auth or LLM calls)
- All LLM-calling endpoints require authentication.
- Rate limiting applied to all LLM endpoints.
- User input `max_length` enforced in Pydantic schema — no raw user input in system prompts.
- No API keys or secrets in source code, logs, or error responses.
- LLM output sanitized before frontend HTML rendering.

7. AI feature checklist (any task that adds or changes an LLM/RAG/agent feature)
- Run `SPL/docs/ai-app-checklist.md` before marking done.
  → Covers: provider choice, prompt versioning, output validation, rate limiting, retries, cost controls.

8. .gitignore includes SPL markdown files
- `CLAUDE.md`, `idea.md`, `planning.md`, `agents.md`, `frontend/agents.md`, `backend/agents.md`, `tests/agents.md` are all present in `.gitignore`.
- `README.md` and `progress.md` are NOT in `.gitignore`.
- Any new `.md` file added during this task that is not user-facing documentation is also in `.gitignore`.

9. progress.md is current
- File exists at the project root.
- All milestones completed in this session have a single batched entry (not one entry per file).
- Each entry records: what was built, concept/pattern, exact locations, and reason.
- Pending items and known gaps are listed.
- No stale or missing milestone entries.

10. Automated validation passes (required — not optional)
- `python SPL/scripts/validate_progress.py <project_root>` exits 0.
  → Checks: all required sections exist, File Map entries exist on disk, no empty required sections.
- `python SPL/scripts/check_compliance.py <project_root> --layer <fe|be>` exits 0 for each layer touched.
  → Checks: no fetch() outside client.ts, no os.getenv() outside config.py, no passlib, tsc/ruff/mypy pass.
- For features with API endpoints: `python SPL/scripts/generate_contracts.py <project_root>` runs without error.
  → Generates `frontend/src/types/api-contracts.generated.d.ts` from progress.md → API Contracts.
  → Then `tsc --noEmit` must pass in frontend/ with the generated types.

**A task is NOT done if any of these scripts fail.** Fix the violation, re-run, then mark done.
