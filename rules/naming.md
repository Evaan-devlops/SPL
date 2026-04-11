# Naming Rules

General:

- Use lowercase kebab-case for folders and filenames unless language conventions differ.
- Use clear, domain-focused names (`chat_service.py`, `useChat.ts`, `apiClient.ts`).
- Avoid generic names like `helpers.ts` when scope can be explicit.

Frontend:

- Components: `PascalCase.tsx`
- Hooks: `useXxx.ts`
- Types: `*.types.ts` or grouped in `types/`
- Feature folders: `features/<feature-name>/`

Backend:

- Feature folder: `app/features/<feature>/` (use consistent term — not "domain" or "module")
- Route module: `router.py` (inside feature folder)
- Service: `service.py` (inside feature folder)
- Schemas: `schemas.py` (inside feature folder)
- DB models: `models.py` (inside feature folder)
- Repository: `repository.py` (inside feature folder)
- Shared helpers: `app/core/<name>.py` (pure functions shared across features)
- Provider adapters: `app/ai/<provider>_provider.py`

Environment variables:

- Uppercase snake case.
- Prefix frontend vars with `VITE_`.
- Backend AI provider keys: no prefix — use provider name directly.
  ```
  # Correct
  VITE_API_URL=http://localhost:8000   # frontend
  OPENAI_API_KEY=sk-...               # backend provider key (no AI_ prefix)
  ANTHROPIC_API_KEY=sk-ant-...        # backend provider key
  SECRET_KEY=...                       # backend auth
  DEBUG=True                           # backend config

  # Wrong
  AI_OPENAI_API_KEY=sk-...            # double-prefixed, confusing
  ```
