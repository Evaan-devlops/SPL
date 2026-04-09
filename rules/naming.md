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

- Route modules: `<domain>.py`
- Services: `<domain>_service.py`
- Schemas: `<domain>.py`
- Provider adapters: `<provider>_provider.py`

Environment variables:

- Uppercase snake case.
- Prefix frontend vars with `VITE_`.
- Group backend AI vars with `AI_` where practical.
