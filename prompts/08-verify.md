# Final Review Prompt

Before calling work done, verify:

1. Scope completion
- Requested features are implemented.
- No required module is missing.

2. Frontend integrity
- App starts locally.
- Typed API client compiles.
- Loading/empty/error states present.

3. Backend integrity
- API starts locally.
- Health endpoint responds.
- Error handling returns structured responses.

4. Env/config integrity
- No secrets committed.
- All required env vars are present in `.env.example`.
- Config is centralized and documented.

5. Contract integrity
- Frontend and backend request/response shapes match.
- API prefix/versioning is consistent.

6. AI/RAG/agent integrity (if applicable)
- Provider isolation is enforced.
- RAG pipeline stages are separated.
- Agent tooling is bounded and observable.

7. Docs and runbook
- README updated with setup/run instructions.
- Any new command or config is documented.

8. Verification evidence
- Include commands run and outcomes.
- Call out known limitations and next steps.

9. Progress tracking current
- `progress.md` exists at the project root.
- All meaningful changes from this session are logged (backend, frontend, data if applicable).
- Any extra features added beyond the request are recorded.
- Any vulnerable or risky areas identified during implementation, debugging, or review are recorded with location, risk, and mitigation.
- Pending items and known gaps are listed.
- If `progress.md` is missing or stale, update it now before marking done.
