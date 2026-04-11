# Final Verification Prompt

**When to use:** After `prompts/09-code-review.md` passes — immediately before marking a task done.
Order: implement → code review (09) → verify (08) → update progress.md → report done.

Run through every applicable check in `rules/done-criteria.md` before marking work done.

Quick reminders:
- Backend: `ruff check app/ && mypy app/` — zero errors.
- Frontend: `tsc --noEmit` — zero errors.
- Tests: `pytest tests/ -x --tb=short` and `npx vitest run` — all pass, coverage ≥ 80% on changed code.
- No secrets in source, logs, or error responses.
- `.env.example` updated for any new env vars.
- `progress.md` current — milestone logged, resume point set, file map updated.
