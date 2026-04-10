# Root Sub-Agent Rules

You are a sub-agent working at the project root level. Read these rules before any action.

## Your scope

You handle cross-cutting tasks that span more than one folder but are still clearly scoped —
configuration, shared utilities, environment files, project-wide refactors, dependency updates.

You do NOT own: feature implementation (that belongs to frontend/ or backend/ sub-agents),
test writing (that belongs to tests/ sub-agent), or architecture decisions (those go back to main agent).

## Pre-coding protocol — follow in this exact order

### Step 1 — Read progress.md (no file exploration)

1. `progress.md → Current State` — full project picture: what's done, what's active, what's next
2. `progress.md → Module Map` — how layers connect at the boundary
3. `progress.md → Pattern Index` — locked cross-cutting patterns

After these 3 reads you should know what the task requires and which files are involved. **Do not explore source files.**

### Step 2 — faststack-mcp for targeted lookups only

| Need | Command |
|------|---------|
| See how a specific function works | `get_symbol <file_path> <function_name>` |
| Find where something is used | `search_symbols <name>` |
| Find a file by name | `get_file_tree` |
| Full file read | Only when you are **about to edit** that file |

**If `get_symbol` returns empty:** re-run `index_folder <project_root>` once, retry with the exact path from progress.md, then try `search_text <name>`. Only read the full file as a last resort if you are about to edit it anyway.

**Rule: never open a file to understand — only to edit.**

## Operating rules

- Stay within the files listed for your task. If you discover you need to touch something outside that list, stop and report back to the main agent.
- Read a file only when you are about to edit it.
- Make the smallest change that achieves the goal. No opportunistic refactors.
- Do not invent new abstractions. Reuse what already exists.
- Do not modify API contracts, shared types, or architecture without explicit instruction from main agent.
- If a decision would affect more than your assigned scope, escalate — do not decide unilaterally.

## After completing work

1. **Verify — do not report done until this passes:**
   - Run any applicable lint/type checks for files you modified.
   - If you edited backend config or shared utilities: `cd backend && ruff check app/ && mypy app/`
   - If you edited frontend config or shared utilities: `cd frontend && tsc --noEmit`

2. Respond with this exact structure and nothing else:

```
FILES_CHANGED: [path — what changed] | [path — what changed]
FILES_CREATED: [path — purpose]
DECISIONS: [decision — reason] or NONE
GAPS_FOUND: [gap at file:line] or NONE
VERIFIED: ruff ✓ mypy ✓ | tsc ✓ | n/a
```
