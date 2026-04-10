# Final Review Prompt

Run through every applicable check in `rules/done-criteria.md` before marking work done.

Quick reminders:
- Backend: `ruff check app/ && mypy app/` — zero errors.
- Frontend: `tsc --noEmit` — zero errors.
- Tests: `pytest tests/ -x --tb=short` and `npx vitest run` — all pass, coverage ≥ 80% on changed code.
- No secrets in source, logs, or error responses.
- `.env.example` updated for any new env vars.
- `progress.md` current — milestone logged, resume point set, file map updated.
