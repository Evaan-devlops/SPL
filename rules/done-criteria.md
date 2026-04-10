# Done Criteria

A task is done only when all applicable checks pass:

1. Frontend UX compliance (frontend tasks — applies where relevant)
- Lazy loading: heavy/infrequent components use `React.lazy()` + `<Suspense>` with layout-matched fallbacks.
- Streaming UX: optimistic placeholder, streaming flag, cancel, auto-scroll, finalization, no broken state on abort.
- Error presentation: one shared surface at app root, no inline scattered error banners.
- Fake backend: `VITE_USE_FAKE_BACKEND` flag, fake code in `*.fake.ts` only, same `ApiResult<T>` shape.

2. Tailwind compliance (frontend tasks)
- Conditional classes use `cn()` — no nested ternaries in `className`.
- No dynamic class interpolation (`bg-${x}-500`) — variant maps used instead.
- Same class pattern appearing 2+ times is extracted.
- `globals.css` contains only resets, base styles, CSS variables.
- All interactive elements have visible `focus-visible:` states.
- Animations have `motion-reduce:` fallbacks.

3. HTTP + Zustand layer compliance (frontend tasks)
- No `fetch()` calls outside `src/lib/http/client.ts`.
- Feature API module exists for every endpoint consumed (`src/features/<feature>/api/`).
- `request<T>()` returns `{ok, data}` or `{ok, error}` — never throws.
- Response validated in API layer (`schemas.ts`) — not in hook, store, or component.
- Error messages sourced from `src/lib/http/errors.ts` — not hardcoded in UI or stores.
- No `fetch()`, JSON parsing, or shape validation in any Zustand store.
- Domain state in `feature.store.ts`, UI state in `ui.store.ts` — not mixed.
- Collections normalized by id — no deeply nested arrays.
- Pure helper functions extracted outside store body.
- Streaming modeled as explicit state machine.
- Optimistic state reconciled with server-confirmed state after stream opens.
- Components use narrow selectors — no whole-store subscriptions.
- `tsc --noEmit` passes.

4. Backend architecture compliance (backend tasks — applies where relevant)
- `main.py` contains only: app creation, logging setup, middleware, router mount, health endpoint.
- No `os.getenv()` outside `app/core/config.py`.
- All response models defined as Pydantic schemas — no raw dicts returned from routes.
- All routes have `response_model=` for output validation.
- Business logic in services — none in route handlers.
- Provider/integration errors caught in services, converted to `HTTPException` with user-safe messages.
- No raw provider errors or stack traces in API responses.
- Streaming uses typed event models (`start`, `delta`, `final`, `error`).
- File writes use temp-file-then-rename pattern.
- Background tasks prevent duplicate concurrent runs.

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

6. .gitignore includes SPL markdown files
- `CLAUDE.md`, `idea.md`, `planning.md`, `agents.md`, `frontend/agents.md`, `backend/agents.md`, `tests/agents.md` are all present in `.gitignore`.
- `README.md` and `progress.md` are NOT in `.gitignore`.
- Any new `.md` file added during this task that is not user-facing documentation is also in `.gitignore`.

6. progress.md is current
- File exists at the project root.
- All milestones completed in this session have a single batched entry (not one entry per file).
- Each entry records: what was built, concept/pattern, exact locations, and reason.
- Pending items and known gaps are listed.
- No stale or missing milestone entries.
