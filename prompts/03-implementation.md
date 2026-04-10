# Implementation Prompt

When implementing, follow these requirements:

1. Use exact file paths
- Always reference precise paths for created/edited files.

2. Keep code minimal but production-leaning
- Use clear module boundaries.
- Avoid unnecessary abstractions.
- Keep defaults safe.

3. Add safe error handling
- Validate inputs.
- Return structured errors.
- Log key failure context without exposing secrets.

4. Update config and documentation
- Update `.env.example` when env vars change.
- Update README when setup/run behavior changes.
- Keep API contracts consistent with backend schemas.

5. Keep architecture disciplined
- Thin route handlers; service layer for business logic.
- Isolate AI providers behind interfaces.
- Keep RAG and agent modules isolated.

6. Write tests before implementation (new behavior only)
- For each new route, service function, or component: write the test first (RED), implement to pass (GREEN), then refactor.
- When fixing a bug: write a test that reproduces it first, then fix.
- See `prompts/05-tdd.md` for test scope rules (what to test per layer, what to skip).
- No "done" without tests passing and coverage ≥ 80% on changed/new code.

7. Verify before reporting done
- Backend: `cd backend && ruff check app/ && mypy app/`
- Frontend: `cd frontend && tsc --noEmit`
- Tests: `cd backend && pytest tests/ -x --tb=short` and `cd frontend && npx vitest run`
- All must pass. If any fail, fix in this session — do not report done.

8. Update progress.md at milestone completion — not per file
- A milestone is: a backend module done, a frontend page done, a full feature working end-to-end, or a significant bug fixed.
- Batch all file changes, routes, and components from a milestone into one progress.md entry. Never write one entry per file.
- For each milestone, record: what was built, concept/pattern used, exact locations, and reason.
- If anything added goes beyond the requested scope, record it in "Extra features added".
- If any area is fragile, unguarded, or likely to break under edge cases, record it in "Vulnerable / risky areas" with location, risk, why it matters, and suggested mitigation.
- Do not write trivial entries. Each entry must be useful for later auditing.
- Format: follow `docs/progress-template.md` from superpowers-lite.

9. Use faststack-mcp for all code exploration
- Run `index_folder <project_root>` once at the start of each session.
- Use `get_symbol` to look up a specific function or class — never read a file to understand it.
- Use `search_symbols` or `search_text` to find references across the codebase.
- Read a file **only when you are about to edit it** — not to orient, confirm, or check.
- If `get_symbol` returns empty: re-index → retry with exact File Map path → `search_text` → full file read only if editing.
