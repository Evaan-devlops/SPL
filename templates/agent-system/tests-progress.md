# Tests Progress — [Application Name]

> **Tests sub-agent memory.** Read this at the start of every testing task.
> Do NOT read source files to orient — this file has everything you need.
> Open a source file only when a test fails unexpectedly and you need to diagnose the root cause.
> Update after every testing milestone.

---

## Tests Current State

> Post-compact restore block for tests context.
> Update after every testing milestone. Keep under 30 lines.

**Last updated:** YYYY-MM-DD

```
TESTS-APP: [app name] — tests layer
TESTS-STACK: pytest (backend) + Vitest (frontend) | DB: real DB in integration tests (no mocks)

COVERAGE SNAPSHOT:
  backend/app/routers/auth.py        — 87%
  backend/app/services/auth_service  — 92%
  frontend/src/hooks/useAuth.ts      — 78%
  frontend/src/pages/Login.tsx       — 85%
  Overall:                           — [X]%

TESTS DONE:
  - auth backend unit + integration  → tests/backend/test_auth_service.py, test_auth_router.py
  - auth frontend unit               → tests/frontend/useAuth.test.ts, Login.test.tsx

ACTIVE: [task description]
  Resume point: [last test file written] — see Resume Point section below

NEXT: [task]

TEST RULES:
  Integration tests → real DB, never mocked
  Unit tests        → mock only external HTTP/LLM boundaries
  Coverage target   → 80% on all changed/new code
  Per test case     → one behavior, clear name, arrange/act/assert
```

---

## Resume Point

> Precise location within the active testing task. Update whenever you stop mid-task.

**Active task:** Task [N] — [description]
**Last file written:** `tests/[path/to/test_file.py]`

**Done within this task:**
- [x] `tests/backend/test_x_service.py` — unit tests for x_service.create(), get()
- [x] `tests/backend/test_x_router.py` — integration test for POST /api/v1/x

**Remaining:**
- [ ] `tests/frontend/useX.test.ts` — hook unit tests
- [ ] `tests/frontend/X.test.tsx` — component tests (loading/error/empty/data states)

**Blockers:** [none / describe if any]

---

## Test File Map

> Every test file and what behavior it covers.
> Update when test files are added. Use this — not directory exploration.

```
tests/
  backend/
    test_auth_service.py   — unit: JWT create/verify, password hash/verify
    test_auth_router.py    — integration: POST /login, /register (real DB)
    test_health_router.py  — integration: GET /health
    conftest.py            — DB session fixture, test client setup
  frontend/
    useAuth.test.ts        — unit: login/logout/token state
    Login.test.tsx         — component: form submit, loading, error states
    setup.ts               — Vitest config, MSW mock server setup
```

---

## Coverage Snapshot

> Per-module coverage. Update after every test run.
> Target: 80% minimum on all changed/new code.

| Module | Coverage | Last tested | Notes |
|--------|----------|-------------|-------|
| `backend/app/routers/auth.py` | 87% | YYYY-MM-DD | missing refresh token path |
| `backend/app/services/auth_service.py` | 92% | YYYY-MM-DD | |
| `frontend/src/hooks/useAuth.ts` | 78% | YYYY-MM-DD | missing logout error case |
| `frontend/src/pages/Login.tsx` | 85% | YYYY-MM-DD | |

---

## Test Pattern Index

> Testing patterns. Locked in — follow without re-deriving.
> Run the `get_symbol` command when you need to understand the source before testing it.

| Pattern | Rule | get_symbol command |
|---------|------|--------------------|
| Backend integration | Real DB via test fixture — never mock | `get_symbol tests/backend/conftest.py db_session` |
| Backend unit | Mock only external HTTP/LLM at the boundary | `get_symbol tests/backend/test_auth_service.py test_login_success` |
| Frontend component | React Testing Library + Vitest, real component tree | `get_symbol tests/frontend/Login.test.tsx` |
| Frontend network | MSW for network mocks — not module mocks | `get_symbol tests/frontend/setup.ts server` |
| Source to test | Read source function signature before writing tests | `get_symbol backend/app/features/[feature]/service.py [fn]` |
| Test naming | `test_[function]_[scenario]_[expected]` | — |
| File naming | Mirror source path: `features/auth/service.py` → `test_auth_service.py` | — |

---

## Untested Areas

> Known gaps in test coverage. Update when gaps are found or filled.

- [ ] `backend/app/services/auth_service.py` — refresh token expiry path
- [ ] `frontend/src/hooks/useAuth.ts` — logout error handling
- [ ] [module] — [what's not tested]

---

## Tests Dev Log

> One entry per completed testing milestone. Keep only last 3 entries.
> Move oldest to `progress-archive.md` when exceeding 3.

---

### [Feature Tests] — [YYYY-MM-DD]

**What was tested:** One sentence.
**Files created/changed:** `tests/path/test_file.py` — what behavior
**Coverage delta:** [module]: X% → Y%
**Bugs found in source:** [bug — or "none"] → reported to orchestrator

---

<!-- Add next entry above this line. Move oldest to progress-archive.md when > 3 entries. -->
