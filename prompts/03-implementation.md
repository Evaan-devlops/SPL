# Implementation Prompt

When implementing, follow these requirements:

1. Use exact file paths
- Always reference precise paths for created/edited files.

2. Provide complete file content when practical
- For new small/medium files, provide full content.
- For large files, provide clear patch sections.

3. Keep code minimal but production-leaning
- Use clear module boundaries.
- Avoid unnecessary abstractions.
- Keep defaults safe.

4. Add safe error handling
- Validate inputs.
- Return structured errors.
- Log key failure context without exposing secrets.

5. Update config and documentation
- Update `.env.example` when env vars change.
- Update README when setup/run behavior changes.
- Keep API contracts consistent with backend schemas.

6. Keep architecture disciplined
- Thin route handlers; service layer for business logic.
- Isolate AI providers behind interfaces.
- Keep RAG and agent modules isolated.

7. Verify before completion
- Run lint/tests where available.
- Confirm frontend and backend start.
- Confirm health endpoint and key API path work.

8. Update progress.md after each meaningful step
- A meaningful step is: a new file created, a route or service added, a component or hook built, a bug fixed, a risky area identified.
- Do not wait until the end. Update as you go.
- For each backend or frontend change, record: what was added, concept/pattern used, exact location, and reason.
- If anything added goes beyond the requested scope, record it in "Extra features added".
- If any area is fragile, unguarded, or likely to break under edge cases, record it in "Vulnerable / risky areas" with location, risk, why it matters, and suggested mitigation.
- Do not write trivial entries. Each entry must be useful for later auditing.
- Format: follow `docs/progress-template.md` from superpowers-lite.
