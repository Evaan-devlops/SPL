# Test-Driven Development Prompt

Write tests before implementation. Every feature and bug fix follows this cycle:

## Cycle

1. **RED — Write a failing test**
   - Define the behavior you expect.
   - Run it. It must fail. If it passes without implementation, the test is wrong.

2. **GREEN — Write minimal implementation**
   - Write only enough code to make the test pass.
   - No extra logic, no speculative features.

3. **IMPROVE — Refactor**
   - Clean up duplication and naming.
   - Do not change behavior — tests must still pass after refactoring.

4. **VERIFY — Check coverage**
   - Run coverage. Target 80%+.
   - Any untested path is a gap — add tests or justify the exception.

---

## What to test per layer

### Backend (FastAPI / Python)
- Route: correct status codes, request validation, error responses
- Service: business logic, edge cases, failure modes
- Parser / transform: correct output for valid input, malformed input, empty input
- WebSocket: message parsing, partial data, invalid payloads
- RAG: retrieval output shape, empty results, chunking edge cases
- Agent: tool call behavior, max iteration handling, tool failure fallback

### Frontend (React / TypeScript)
- Component: renders correct output for props, loading state, error state, empty state
- Hook: state transitions, async resolution, failure handling
- API client: correct request shape, error parsing, typed response handling
- Stream parser: valid chunks, partial chunks, malformed chunks

### Data layer (if present)
- SQL queries: expected rows, no rows, constraint violations
- JSON/JSONL validation: valid schema, missing fields, extra fields, wrong types
- Ingestion: source processing, metadata preservation, failure isolation

---

## Rules

- Never skip the RED step — a test that was never failing gives false confidence.
- Tests must be isolated — no shared mutable state between tests.
- Test behavior, not implementation details — do not test private internals.
- When fixing a bug: write a test that reproduces it first, then fix.
- No "done" unless tests pass and coverage is at 80%+.

## Test scope discipline (token efficiency)

Write tests for critical paths only. Avoid verbose, low-value tests:

- **Test:** auth flows, service logic, error responses, state transitions, API contract shapes
- **Skip:** trivial getters/setters, pure pass-through wrappers, framework boilerplate
- **One test file per feature module** — not one test file per file in the module.
- **Prefer integration tests over unit tests** for backend routes — one test that calls the real stack is worth more than three mocks.
- Keep test files under 200 lines. If a test file grows beyond that, split by scenario group, not by file size.

---

## Verification commands

```bash
# Backend
pytest --cov=app --cov-report=term-missing

# Frontend
npm run test -- --coverage
```

Output expected: all tests green, coverage report visible, no uncovered critical paths.
