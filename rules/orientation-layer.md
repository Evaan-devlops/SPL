# Orientation Layer — Universal Agent Discipline

> **This file is stack-agnostic.** Nothing here mentions FastAPI, React, Tailwind, or any specific technology.
> These rules apply to any agent, any stack, any project using SPL.
>
> Stack-specific rules (FastAPI, React, Zustand, Tailwind, etc.) live in the rules/ folder
> and are loaded **on-demand** per the rule-manifest. This separation means you can swap
> the stack-specific rules for a different stack (Next.js, Django, Vue) and these orientation
> rules remain unchanged.

---

## 1. Memory anchor (pre-coding protocol)

Before touching any file, orient using memory — not source code.

**Step 1 — read the memory anchor:**

| What you need | Where to find it |
|---------------|-----------------|
| What's been built, what's active | `progress.md → Current State` |
| Where you left off | `progress.md → Resume Point` |
| Every file and its key exports | layer `progress.md → File Map` |
| Locked patterns | `progress.md → Pattern Index` |
| FE↔BE contracts | `progress.md → API Contracts` |
| All environment variables | `progress.md → Env Registry` |

After reading `progress.md` you should know what to build and which files are involved.
**No source file should need to be opened yet.**

**Step 2 — targeted lookups only:**

Use your indexed code search tool to look inside specific symbols when needed.
Never open a file to orient yourself — only when you are about to edit it.

---

## 2. File read discipline

- **Read a file only when you are about to edit it.** Not before. Not to confirm. Not "just to check."
- When you need one function: use `get_symbol`.
- When you need to find references: use `search_symbols`.
- When you need to find a pattern: use `search_text`.
- When you must read a large file: use offset + limit (read only the section you need).

**Read ≠ orientation. Read = imminent edit.**

---

## 3. Response discipline

- No code blocks in response text unless the user explicitly asked to see code.
- Write to files using tools. Describe what changed in one sentence.
- No preamble. Do not restate the task. Act on it.
- Milestone completion messages: 3–5 lines max — what was done, what file changed, what is next.
- No trailing summaries after completing a task. The diff shows what changed.

**Terse Engineering Mode** (global, always active — see `~/.claude/rules/common/terse-mode.md`):
- Default: **Lite** — concise professional tone, answer first, no filler.
- `/terse-full`: caveman compression — labels + directives, drop articles.
- `/terse-ultra`: fragment-only, minimum tokens, labels + values.
- For complex tasks in any mode, always include: `DECISION / REASON / FILES / NEXT`.

---

## 4. Context hygiene

Context window is finite. Every tool result and every file read stays in context for the session.

- Prefer `Edit` over `Write` — Edit sends only the diff; Write sends the full file.
- After writing or editing a file, do not echo its contents in your response.
- Never paste full file contents in a response.
- Close off open sub-agent results quickly — read the structured report, act on it, move on.

---

## 5. Memory anchor maintenance (progress.md)

**After every milestone, update the memory anchor before stopping.**

Sub-agent update checklist (every layer milestone):
- [ ] `Current State` — add completed work to DONE list
- [ ] `Resume Point` — clear done steps; update remaining or mark complete
- [ ] `File Map` — add every new file with its key exports
- [ ] `Dev Log` — one batched entry (not one entry per file)

Orchestrator update checklist (after all layers done):
- [ ] `Current State` — update FEATURES DONE / ACTIVE / NEXT; increment milestone counter
- [ ] `Decision Log` — add cross-layer decisions
- [ ] `API Contracts` — verify in sync with what was built
- [ ] `Env Registry` — add new env vars
- [ ] `Dev Log` — one feature-level entry

**No milestone is done until its progress.md is current.**

---

## 6. Context compression protocol

At 3 milestones completed, the context must be compressed.

1. Update all progress files fully (all sections current)
2. Reset milestone counter to 0
3. Output the compact block and stop — do not continue until user runs `/compact`

After `/compact`: read `progress.md → Current State` to restore full project knowledge.
**Never rely on conversation history for project knowledge.** Everything must be in `progress.md`.

---

## 7. Sub-agent report format

Sub-agents return **only** the structured report block. No narration, no explanations.
Verbose responses from sub-agents bloat the orchestrator's context.

Required fields (all must be present — missing fields = malformed report):

```
FILES_CHANGED: <path — what changed> | ...
FILES_CREATED: <path — purpose> | ...
DECISIONS: <decision — reason> | NONE
CONTRACT_CHANGES: <change — orchestrator must update root progress.md> | NONE
GAPS_FOUND: <gap at file:line> | NONE
VERIFIED: <tsc ✓ | ruff ✓ mypy ✓ | pytest N passed>
```

**Orchestrator validation gate:** before acting on a sub-agent report, verify all 6 fields
are present. If any field is missing, re-prompt the sub-agent — do not silently accept.

---

## 8. Validation gates (enforced, not optional)

### After each sub-agent milestone:

```
[ ] validate_progress.py <project_root> — must exit 0
[ ] check_compliance.py <project_root> --layer <fe|be> — must exit 0
```

Both scripts live in `SPL/scripts/`. If either exits non-zero, the milestone is NOT done.
Fix violations before proceeding to the next task or spawning the next sub-agent.

### Before final "done":

```
[ ] generate_contracts.py <project_root> — regenerates TypeScript types from API Contracts
[ ] tsc --noEmit in frontend/ — must pass with generated contract types
```

This turns the API Contracts table from a convention into a tested assertion.

---

## 9. Error handling discipline (universal)

- Handle errors explicitly at every boundary.
- Never silently swallow errors (no empty catch blocks, no bare `except: pass`).
- User-facing code: provide friendly messages, never raw exceptions.
- Server-side: log the full exception with context; return a safe summary to the client.
- Validate all input at system boundaries (user input, API responses, file content).
- Fail fast: if a required config value is missing, raise at startup — not at first use.

---

## 10. SPL version tracking

Every project records which SPL version it initialized with.

In `CLAUDE.md`:
```
SPL_VERSION: 1.2.0
```

When SPL rules change, compare your project's recorded version against `SPL/VERSION`.
Run a diff on `CLAUDE.md` and `SPL/templates/CLAUDE.md` to see what rules changed.
Update your project's CLAUDE.md to adopt new rules explicitly — never silently inherit stale ones.

---

## What is NOT in this file

Stack-specific patterns (FastAPI route shapes, React component conventions, Tailwind class rules, etc.)
belong in the `rules/` folder and are loaded on-demand per `rules/rule-manifest.md`.

This file only contains discipline that is universal: orientation, file reads, responses, memory,
validation gates. These rules work identically whether the stack is FastAPI+React, Django+Vue,
Express+Next.js, or any other combination.
