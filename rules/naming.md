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

- Feature folder: `app/features/<domain>/`
- Route module: `router.py` (inside feature folder)
- Service: `service.py` (inside feature folder)
- Schemas: `schemas.py` (inside feature folder)
- DB models: `models.py` (inside feature folder)
- Repository: `repository.py` (inside feature folder)
- Provider adapters: `app/ai/<provider>_provider.py`

Environment variables:

- Uppercase snake case.
- Prefix frontend vars with `VITE_`.
- Group backend AI vars with `AI_` where practical.
