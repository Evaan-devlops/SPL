# React Pattern

## Folder structure

```
src/
  app/                            # app shell, routing, providers
  features/
    <feature>/
      api/
        <feature>Api.ts           # typed API calls using request<T>()
        schemas.ts                # zod schemas or type guards for response validation
      components/                 # feature-scoped components
      hooks/                      # feature-scoped hooks (business logic lives here)
      stores/
        <feature>.store.ts        # domain/server-backed state (Zustand)
        ui.store.ts               # pure UI/session state (separate store)
      types.ts                    # feature-scoped types
      index.ts                    # public exports
  components/                     # shared UI components (reused across features)
  hooks/                          # shared hooks
  lib/
    http/
      client.ts                   # only file that calls fetch()
      errors.ts                   # ApiError type, error mapping, message extraction
      index.ts                    # public re-exports
    env.ts                        # all VITE_ env vars — only place for import.meta.env
  types/                          # global shared types
```

## Rules

- `src/lib/http/client.ts` is the only file that may call `fetch()` — never in components, hooks, or stores.
- All API calls go through `src/features/<feature>/api/<feature>Api.ts` — no inline fetch anywhere else.
- All env access goes through `src/lib/env.ts` — no direct `import.meta.env` in components or hooks.
- Business logic belongs in hooks (`features/<feature>/hooks/`) — not in components.
- Domain state in `<feature>.store.ts`, UI state in `ui.store.ts` — never mixed.
- Every component must handle: loading state, error state, empty state.
- TypeScript strict mode — no `any`, no untyped props.
- Conditional classes use `cn()` — no nested ternaries in `className`.

## Code shapes

See `docs/http-layer-pattern.md` for:
- Full `client.ts` and `errors.ts` implementation
- Feature API module pattern (`<feature>Api.ts` + `schemas.ts`)

See `rules/zustand-rules.md` for:
- Store architecture (domain store vs ui.store)
- Normalized state, streaming state machine, optimistic updates
- Narrow selector rules and examples
