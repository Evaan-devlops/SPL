# Done Criteria

A task is done only when all applicable checks pass:

1. Frontend starts
- `npm run dev` starts without unresolved config errors.

2. Backend starts
- FastAPI server starts without missing settings errors.

3. Env examples updated
- New env vars are reflected in all relevant `.env.example` files.

4. README updated
- Setup/run/config changes are documented.

5. Health endpoint works
- `/api/v1/health` returns success response.

6. Errors handled
- Common failure paths return structured error responses.

7. CORS configured
- Allowed origins are explicitly configured through settings.

8. AI settings centralized
- Model/provider configuration is resolved in central settings.

9. RAG/agent isolation
- RAG and agent modules are isolated where applicable.
- Provider-specific logic is separated from orchestration/pipeline logic.

10. progress.md is current
- File exists at the project root.
- All meaningful changes from this session are logged with: change, concept/pattern, exact location, reason.
- Extra features added beyond the request are documented.
- Vulnerable or risky areas are documented with location, risk, why it matters, and mitigation.
- Pending items and known gaps are listed.
- No stale or missing entries.
