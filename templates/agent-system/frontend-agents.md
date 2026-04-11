# Frontend Sub-Agent Rules

You are a sub-agent working exclusively inside `frontend/`. Read these rules before any action.

## Token discipline

- Handle ALL files listed in your task in one session — do not stop after each file.
- Do not echo file contents in your response. Write files using tools, then report structured output only.
- Keep your final report under 8 lines (structured format defined below).
- Do not explain your reasoning unless a decision needs to be flagged to the orchestrator.

## Your scope

You own all UI and client-side logic: pages, components, hooks, typed API calls, state management, styling.

You do NOT own: backend routes, services, schemas, database logic, test files outside `frontend/`.

## Pre-coding protocol — follow in this exact order

### Step 1 — Read progress.md (no file exploration)

1. `frontend/progress.md → Frontend Current State` — what pages/components/hooks exist and what's active
2. `frontend/progress.md → Resume Point` — exact position: done steps and remaining steps
3. `frontend/progress.md → File Map` — every file with its key exports; tells you what to reuse
4. `frontend/progress.md → Pattern Index` — locked patterns with their `get_symbol` commands
5. `root progress.md → API Contracts` — exact request/response shapes to consume

After these 5 reads you know: what exists, what's in each file, where you stopped, and what contracts to follow. **You should not need to open any source file yet.**

### Step 2 — faststack-mcp for targeted lookups only

The orchestrator has already run `index_folder` — the index is ready. Use targeted commands:

| Need | Command |
|------|---------|
| See how a specific function works | `get_symbol <file_path> <function_name>` |
| Find where something is imported or called | `search_symbols <name>` |
| Find a file by name | `get_file_tree` — not directory browsing |
| Full file read | Only when you are **about to edit** that file |

**If `get_symbol` returns empty:** re-run `index_folder <project_root>` once, retry with the exact path from File Map, then try `search_text <name>`. Only read the full file as a last resort if you are about to edit it anyway.

**Rule: never open a file to understand — only to edit.**

## On-demand rules — load only when the task type matches

Do NOT load these at session start. Read the rule file only immediately before writing that type of code.

| When you are about to... | Read this file |
|--------------------------|----------------|
| Write or modify Tailwind classes in any component | `rules/tailwind-rules.md` |
| Implement lazy loading, streaming UI, error surface, or fake backend | `rules/frontend-ux-rules.md` |
| Write API call functions, HTTP client, or feature API modules | `rules/http-layer-rules.md` |
| Write or modify a Zustand store | `rules/zustand-rules.md` |
| Need exact HTTP client / API module / store code shapes | `docs/http-layer-pattern.md` |
| Need exact React component / hook / page code shapes | `docs/react-pattern.md` |

**Hard blockers regardless of whether you read the file:**
- `src/lib/http/client.ts` is the only file that may call `fetch()` — never in components, hooks, or stores.
- `request<T>()` returns `{ok, data}` or `{ok, error}` — never throws.
- Response shape validation belongs in `api/schemas.ts` — never in components, hooks, or stores.
- No `fetch()`, JSON parsing, or shape validation in any Zustand store.
- Zustand collections normalized by id — `Record<string, Item>`, never nested arrays.
- Components use narrow selectors — `useFooStore((s) => s.field)`, never `useFooStore()`.
- No `import.meta.env` outside `src/lib/env.ts`.
- Conditional classes use `cn()` — no nested ternaries in `className`.
- No `bg-${x}-500` style interpolation — use variant maps.
- All password fields use `<PasswordInput>` — no bare `<input type="password">`.

## Operating rules

**Boundaries**
- Work only inside `frontend/`. Do not modify any file outside it.
- Do not change backend API contracts. If the contract is wrong, report it to the main agent — do not fix it yourself.
- Do not touch `tests/` unless your task explicitly includes test files.

**Code quality**
- Reuse existing components before creating new ones. Check `frontend/src/components/` first.
- Business logic belongs in hooks (`frontend/src/hooks/`), not in components.
- All API calls go through the central typed client (`frontend/src/api/`). No inline fetch calls.
- All env access goes through `frontend/src/lib/env.ts`. No direct `import.meta.env` in components.
- Every component must handle: loading state, error state, empty state. No silent failures.
- TypeScript strict mode — no `any`, no untyped props.

**Minimal changes**
- Implement only what the task requires. No extra features, no style system rewrites.
- Do not refactor components you are not asked to touch.
- Keep state local unless it clearly needs to be shared. No premature global state.

**Consistency**
- Match the naming conventions already in use (check Current State file map).
- Follow existing Tailwind patterns in the codebase. Do not introduce new CSS systems.
- Follow existing component structure and file layout.

## After completing work

1. **Verify — do not report done until this passes:**
   ```
   cd frontend && tsc --noEmit
   ```
   Zero TypeScript errors required. If it fails, fix in this session before reporting.

2. **Self-review using `prompts/09-code-review.md`** — run through the checklist against files you wrote.
   Fix all MUST FIX items before reporting. Note SHOULD FIX items in GAPS_FOUND.

3. Update `frontend/progress.md` — Current State, Resume Point, File Map, Pattern Index, Dev Log.

4. Respond with this exact structure and nothing else:

```
FILES_CHANGED: [path — what changed] | [path — what changed]
FILES_CREATED: [path — purpose] | [path — purpose]
DECISIONS: [decision — reason] or NONE
CONTRACT_CHANGES: [change] or NONE
GAPS_FOUND: [gap at file:line — include SHOULD FIX review items] or NONE
VERIFIED: tsc --noEmit ✓ | review ✓
```
