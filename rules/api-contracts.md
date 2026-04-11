# API Contract Rules

1. Schema discipline
- Define request and response models explicitly (Pydantic on backend, TypeScript types on frontend).
- Do not return untyped arbitrary payloads for stable endpoints.

2. Typed frontend consumption
- Frontend API layer must expose typed functions and typed responses.
- UI components should consume typed service results, not raw fetch responses.

3. Error response convention
- Standard error shape for all endpoints:
  ```json
  { "detail": "user-safe message" }
  ```
- `detail` is always a plain string — user-safe, no stack traces, no internal paths.
- Pydantic validation errors (422) are flattened by `validation_error_handler` into the same `{"detail": "field: message | field: message"}` shape — never the default nested array.
- Preserve HTTP status semantics: 400 bad input, 401 unauthenticated, 403 forbidden, 404 not found, 409 conflict, 422 validation, 500 server error, 502 upstream failure.
- Do not wrap errors in a nested `error` object — keep it flat.
- `request_id` is optional. If added, it must come from middleware (not per-handler) so it appears in every response uniformly.
  Default shape with no middleware: `{"detail": "..."}`. Shape with request-id middleware: `{"detail": "...", "request_id": "..."}`.
  Document the chosen shape in `progress.md → API Contracts` before any agent implements it.

4. Versioned API prefix
- Prefer `/api/v1/...` for all stable routes.
- Avoid mixing unversioned and versioned public routes.

5. Contract synchronization
- When backend schema changes, update frontend types in the same change set.
- Include a contract verification step before done.
