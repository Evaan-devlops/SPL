# Debugging Prompt

When debugging, follow this sequence:

1. Reproduce the issue
- Capture exact steps, input, and expected vs actual behavior.
- Record timestamps and relevant request IDs.

2. Isolate the failing layer
- Frontend UI/state
- API client
- Backend route/service
- External provider (AI/vector DB/tool)

3. Verify env/config
- Confirm required env vars exist and are loaded correctly.
- Validate base URLs, API prefixes, model IDs, and provider keys.

4. Verify request/response shapes
- Inspect payloads and schema validation paths.
- Confirm typed contracts match frontend/backend expectations.

5. Inspect logs
- Review backend logs for stack traces and warnings.
- Correlate client-side errors with server-side events.

6. Fix root cause
- Avoid patching symptoms.
- Keep the fix small, explicit, and testable.

7. Add regression check
- Add/extend test or reproducible verification step.
- Document the failure mode and validation command.

8. Update progress.md
- After fixing a bug, log the fix under the relevant Backend or Frontend section in `progress.md`.
- If the debugging process revealed a fragile, unguarded, or risky area — even if not the direct cause — log it in the "Vulnerable / risky areas" section with: location, risk, why it matters, recommended mitigation.
- Only log areas that are genuinely risky. Do not add noise.

Output format:

- Reproduction
- Root cause
- Fix summary
- Regression check
