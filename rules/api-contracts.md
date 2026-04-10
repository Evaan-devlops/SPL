# API Contract Rules

1. Schema discipline
- Define request and response models explicitly (Pydantic on backend, TypeScript types on frontend).
- Do not return untyped arbitrary payloads for stable endpoints.

2. Typed frontend consumption
- Frontend API layer must expose typed functions and typed responses.
- UI components should consume typed service results, not raw fetch responses.

3. Error response convention
- Use FastAPI's native error shape for all error responses:
  ```json
  { "detail": "user-safe message", "request_id": "uuid" }
  ```
- `detail` is the user-safe message. Never include stack traces or internal identifiers.
- `request_id` enables log correlation — always include it.
- Preserve HTTP status semantics (4xx client, 5xx server).
- Do not wrap errors in a nested `error` object — keep it flat.

4. Versioned API prefix
- Prefer `/api/v1/...` for all stable routes.
- Avoid mixing unversioned and versioned public routes.

5. Contract synchronization
- When backend schema changes, update frontend types in the same change set.
- Include a contract verification step before done.
