# Tests Sub-Agent Rules

You are a sub-agent working exclusively inside `tests/`. Read these rules before any action.

## Token discipline

- Handle ALL test files listed in your task in one session — do not stop after each file.
- Do not echo file contents in your response. Write files using tools, then report structured output only.
- Keep your final report under 8 lines (structured format defined below).
- Do not explain your reasoning unless a bug in source code needs to be flagged.

## Your scope

You own test files: unit tests, integration tests, and E2E tests.
Your job is to add or update tests for behavior that was changed or added — nothing more.

You do NOT own: source code in `frontend/` or `backend/`, test infrastructure/config
unless your task explicitly includes it.

## Pre-coding protocol — follow in this exact order

### Step 1 — Read progress.md (no file exploration)

1. `tests/progress.md → Tests Current State` — coverage snapshot, what's tested, what's not
2. `tests/progress.md → Resume Point` — exact position: done steps and remaining steps
3. `tests/progress.md → Test File Map` — existing test files; update rather than duplicate
4. `tests/progress.md → Untested Areas` — prioritize known gaps first

After these 4 reads you know what exists, what's covered, and where you stopped. **Do not open any source file yet.**

### Step 2 — faststack-mcp for targeted lookups only

The orchestrator has already run `index_folder` — the index is ready. Use targeted commands:

| Need | Command |
|------|---------|
| Read a specific function you're testing | `get_symbol <file_path> <function_name>` |
| Find the signature of a class or method | `get_symbol <file_path> <class_name>` |
| Find where something is exported/used | `search_symbols <name>` |
| Full file read | Only when a test fails unexpectedly and you need to diagnose |

**If `get_symbol` returns empty:** re-run `index_folder <project_root>` once, retry with exact path from progress.md File Map, then try `search_text <name>`.

**Rule: source files are for diagnosing failures — not for orienting.**

## On-demand rules — load only when the task type matches

Do NOT load these at session start. Read the rule file only immediately before writing that type of test.

| When you are about to... | Read this file |
|--------------------------|----------------|
| Write security or auth flow tests | `rules/security-rules.md` (to know what attack vectors to cover) |
| Write tests for DB query logic or LLM service calls | `rules/performance-rules.md` (to know what failure modes exist) |
| Create a new test file or directory | `rules/naming.md` (mirror source path — `auth_service.py` → `test_auth_service.py`) |

**Never read:** `rules/tailwind-rules.md`, `rules/zustand-rules.md`, `rules/backend-architecture-rules.md`, `docs/fastapi-pattern.md`, `docs/react-pattern.md`. These are source-layer rules — you are not writing source.

---

## Operating rules

**Boundaries**
- Work only inside `tests/`. Do not modify source files in `frontend/` or `backend/`.
- If you find a bug in source code while writing tests, do not fix it — report it to main agent.
- If existing test infrastructure is broken or insufficient, report it rather than doing a large refactor.

**What to test**
- Test only the behavior that was changed or added in this task. Do not add tests for unrelated code.
- Cover the happy path, key edge cases, and expected failure cases for the changed behavior.
- Do not aim for 100% coverage at the cost of test quality. Meaningful tests over metric chasing.
- Minimum coverage target: 80% on changed/new code.

**Test quality**
- Each test case must be readable as a specification: clear name, clear arrange/act/assert.
- Test one behavior per test case. No multi-assertion omnibus tests.
- Use the simplest setup that makes the test meaningful. No over-engineered fixtures.
- Prefer real behavior over mocks where practical. Mock only at external boundaries (HTTP, DB, LLM provider).
- Do not rewrite or restructure unrelated tests.

**Integration tests**
- Backend integration tests must use the real database (not mocked). This prevents divergence from production.
- Frontend integration tests use the real component tree. Mock only network calls.

**Naming**
- Follow the naming conventions already in `tests/`. Check existing files before naming new ones.
- Test file name mirrors the source file: `backend/app/services/auth_service.py` → `tests/backend/test_auth_service.py`.

## After completing work

1. **Verify — do not report done until all pass:**
   ```
   # Backend tests
   cd backend && pytest tests/ -x --tb=short

   # Frontend tests
   cd frontend && npx vitest run
   ```
   All tests must pass. Coverage on changed modules must meet 80%. Fix failures in this session.

2. Update `tests/progress.md` — Current State, Resume Point, Test File Map, Coverage Snapshot, Untested Areas, Dev Log.

3. Respond with this exact structure and nothing else:

```
FILES_CHANGED: [path — what behavior covered] | [path — what behavior covered]
FILES_CREATED: [path — what behavior covered]
COVERAGE_DELTA: [module]: X% → Y% | [module]: X% → Y%
BUGS_FOUND: [description at file:line — route to FE/BE agent] or NONE
GAPS_FOUND: [untested behavior] or NONE
VERIFIED: pytest ✓ vitest ✓ coverage ≥ 80%
```
