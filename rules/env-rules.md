# Environment Rules

1. Never commit secrets
- Do not commit real API keys, tokens, passwords, or private endpoints.
- Commit only `.env.example` files.

2. Every env variable must exist in `.env.example`
- If code introduces a new env var, update:
  - root `.env.example` (cross-service values)
  - `frontend/.env.example` (Vite-exposed values)
  - `backend/.env.example` (server-only values)

3. Env examples must be documented
- README must describe each env file and when it is used.
- Include defaults where safe and placeholders where sensitive.

4. Frontend env access must go through a wrapper
- Access `import.meta.env` only in a dedicated module (e.g., `src/lib/env.ts`).
- Validate required variables early and fail fast in development.

5. Backend config must be centralized
- Read env vars in one settings module (e.g., `app/core/settings.py`).
- Inject settings into services/routes instead of reading env everywhere.

6. Keep env scope minimal
- Frontend must only receive non-secret, public configuration.
- Backend keeps secrets private and never returns them in API responses.
