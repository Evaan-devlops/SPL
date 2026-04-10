# Idea Processor Prompt

Triggered when the user says: **"process idea.md"**

---

## The flow

```
idea.md (user writes/refines)
    → "process idea.md"
    → Claude reads idea.md and generates/updates planning.md
    → user reviews planning.md
    → user edits idea.md to refine
    → "process idea.md" again → planning.md updated
    → repeat until user is satisfied
    → "Plan approved"
    → CLAUDE.md created from planning.md
    → progress.md initialized
    → coding starts
```

Do not write any code. Do not create CLAUDE.md. Do not initialize progress.md.
All of that happens only after **"Plan approved"**.

---

## Step 1 — Read idea.md

Read the full contents of `idea.md` at the project root.
Extract all entries that are not marked `[processed]`.

---

## Step 2 — Classify each entry

Each entry is one of:

| Type | Signal words | Example |
|------|-------------|---------|
| New feature | "I want", "add", "build", "create" | "I want a login page" |
| Change | "change", "update", "modify", "instead" | "Change the dashboard to show 10 items" |
| Removal | "remove", "don't need", "drop" | "Remove the export button" |
| Constraint / rule | "always", "never", "must", "should" | "All APIs must return request_id" |
| Question | "how", "why", "what", "is it" | "How should auth work?" |
| Unclear | None of the above | Anything ambiguous |

For **unclear** entries: ask one focused clarifying question before proceeding. Do not guess.

---

## Step 3 — Generate or update planning.md

Using `docs/planning-template.md` as the format, produce a `planning.md` at the project root.

Rules:
- If `planning.md` does not exist yet: create it fully populated from idea.md.
- If `planning.md` already exists: update only the sections affected by the new entries. Do not erase existing approved content.
- Every task must have: objective, lane (FE/BE/Both/Data), exact file paths, dependencies, verification command, done criteria.
- Tasks must be small — one clear deliverable each.
- Include risks and open questions if anything is ambiguous.
- Constraints and rules from idea.md go into the Architecture or a Notes section — do not turn them into tasks.

---

## Step 4 — Present a summary to the user

After updating `planning.md`, show a brief summary:

```
planning.md updated.

Changes made:
- [what was added or changed in planning.md]

Open questions (if any):
- [anything still unclear]

Review planning.md. Edit idea.md if you want to refine anything, then say "process idea.md" again.
When satisfied, say "Plan approved".
```

---

## Step 5 — On "Plan approved"

When the user says **"Plan approved"**:

1. Generate `CLAUDE.md` at the project root from `planning.md` content using this format:

```markdown
# [Project Name]

[One sentence — what this application does.]

## Stack

- Frontend: React + TypeScript + Vite + Tailwind — `frontend/`
- Backend: FastAPI — `backend/`
- Data: [from planning.md or "None"]
- AI / RAG / Agents: [from planning.md or "None"]
- Auth: [from planning.md]

## Superpowers-lite rules

### Core rules — always load at session start

These are small and universal. Read them once before any work:

- superpowers-lite/prompts/00-system.md
- superpowers-lite/rules/coding-standards.md
- superpowers-lite/rules/naming.md
- superpowers-lite/rules/env-rules.md
- superpowers-lite/rules/api-contracts.md
- superpowers-lite/rules/done-criteria.md

### On-demand rules — load only when the task type matches

Do NOT load these at session start. Read the relevant file only when you are about to do that type of work.

| When you are about to... | Read this file |
|--------------------------|----------------|
| Write any backend code | `superpowers-lite/rules/backend-architecture-rules.md` |
| Write or modify Tailwind classes in any component | `superpowers-lite/rules/tailwind-rules.md` |
| Implement lazy loading, streaming UI, error surface, or fake backend | `superpowers-lite/rules/frontend-ux-rules.md` |
| Write API call functions, HTTP client, or feature API modules | `superpowers-lite/rules/http-layer-rules.md` |
| Write or modify a Zustand store | `superpowers-lite/rules/zustand-rules.md` |
| Need exact backend code shapes (routes, services, DI) | `superpowers-lite/docs/fastapi-pattern.md` |
| Need exact frontend HTTP/API layer code shapes | `superpowers-lite/docs/http-layer-pattern.md` |
| Need exact React component/hook/store code shapes | `superpowers-lite/docs/react-pattern.md` |
| Adding auth, handling user→LLM input, or adding any new endpoint | `superpowers-lite/rules/security-rules.md` |
| Writing DB queries, LLM service calls, or embedding pipelines | `superpowers-lite/rules/performance-rules.md` |

## Project facts

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`
- API prefix: `/api/v1`
- Backend env: `backend/.env`
- Frontend env: `frontend/.env`
- Key backend modules: [from planning.md]
- Key frontend pages: [from planning.md]

## Session start

At the start of every new session:
1. Read `prompts/00-system.md` from superpowers-lite.
2. Read `progress.md → ## Context Snapshot` — single block with full project state: done features, active task, contracts, decisions, gaps. Do not read source files to orient yourself.
3. Read `planning.md` to confirm the active task.
4. Run `index_folder <project_root>` via faststack-mcp.
5. Begin work.

After completing each milestone, update all sections of `progress.md` and suggest `/compact`.

## Agent orchestration

The main agent owns the full feature request. Sub-agents own isolated, folder-scoped tasks.

### When to spawn a sub-agent

Spawn a sub-agent when the task is clearly scoped to one folder (frontend/, backend/, tests/) and large enough that doing it inline would bloat the main context. Do not spawn sub-agents for small single-file edits or for tasks that require simultaneous cross-layer decisions.

### How to spawn a sub-agent

Always include in the sub-agent prompt:
1. The relevant `agents.md` for its folder — paste the full contents or instruct it to read that file first.
2. The `progress.md → ## Current State` section — so it has the full picture without exploring files.
3. The exact task: what to build, which files to touch, expected output, done criteria.
4. The folder boundary: "work only inside `frontend/`" or "work only inside `backend/`".

### Delegation routing

| Task type | Sub-agent to use | agents.md to inject |
|-----------|-----------------|---------------------|
| UI, page, component, hook, frontend API call | Frontend sub-agent | `frontend/agents.md` |
| API endpoint, service, schema, DB, provider | Backend sub-agent | `backend/agents.md` |
| Test additions, coverage, regression checks | Tests sub-agent | `tests/agents.md` |
| Cross-cutting config, shared utilities | Root sub-agent | `agents.md` |
| Multi-area feature (FE + BE + tests) | Split into separate tasks, spawn separate sub-agents per area, merge results |

### Main agent responsibilities

- Understand the full feature before splitting.
- Make all architecture and API contract decisions before delegating — sub-agents follow contracts, they do not invent them.
- After sub-agents complete, review outputs for consistency and merge.
- Update `progress.md → ## Current State` after all sub-agents finish.

## Input and tracking

- `idea.md` — write all new ideas, changes, bugs, rules here. Say "process idea.md" to act.
- `planning.md` — current task plan. Updated by Claude when idea.md is processed.
- `progress.md` — full development log + Current State briefing. Always kept current by Claude.
- `agents.md` — root sub-agent rules (inject when spawning a root-level sub-agent).
- `frontend/agents.md` — frontend sub-agent rules (inject when spawning a frontend sub-agent).
- `backend/agents.md` — backend sub-agent rules (inject when spawning a backend sub-agent).
- `tests/agents.md` — tests sub-agent rules (inject when spawning a tests sub-agent).
```

2. Initialize `progress.md` at the project root using `docs/progress-template.md`.
   Fill in `Current State` from planning.md:
   - FEATURES DONE: empty
   - ACTIVE: Task 1 — [description], all sub-agents: not started
   - NEXT: Task 2, Task 3
   - API Contracts: list contracts defined in planning.md
   - Decision Log: list decisions already locked in planning.md
   - Env Registry: list env vars defined in planning.md
   - Milestones since /compact: 0

3. Initialize `frontend/progress.md` using `superpowers-lite/templates/agent-system/frontend-progress.md`.
   Fill in:
   - FE-APP, FE-STACK, FE-API-BASE from planning.md
   - FE-PAGES DONE: empty
   - FE-ACTIVE: Task 1 frontend portion
   - FE-ENV: list VITE_ vars from planning.md
   - FE-CONTRACTS CONSUMING: list endpoints from planning.md
   - Resume Point: Task 1 — all steps remaining

4. Initialize `backend/progress.md` using `superpowers-lite/templates/agent-system/backend-progress.md`.
   Fill in:
   - BE-APP, BE-STACK, BE-URL from planning.md
   - BE-MODULES DONE: empty
   - BE-ACTIVE: Task 1 backend portion
   - BE-ENV: list backend env vars from planning.md
   - BE-CONTRACTS EXPOSED: list endpoints from planning.md
   - Resume Point: Task 1 — all steps remaining

5. Initialize `tests/progress.md` using `superpowers-lite/templates/agent-system/tests-progress.md`.
   Fill in:
   - TESTS-APP from planning.md
   - COVERAGE SNAPSHOT: empty
   - TESTS DONE: empty
   - ACTIVE: Task 1 testing portion

3. Create or update `.gitignore` at the project root. Ensure it contains:
   ```
   # SPL orchestration files — not for version control
   CLAUDE.md
   idea.md
   planning.md
   agents.md
   frontend/agents.md
   backend/agents.md
   tests/agents.md
   ```
   `README.md` and `progress.md` must NOT be in `.gitignore`.

5. Create the folder-scoped agent files at the project root:
   - `agents.md` — copy from `superpowers-lite/templates/agent-system/agents.md`
   - `frontend/agents.md` — copy from `superpowers-lite/templates/agent-system/frontend-agents.md`
   - `backend/agents.md` — copy from `superpowers-lite/templates/agent-system/backend-agents.md`
   - `tests/agents.md` — copy from `superpowers-lite/templates/agent-system/tests-agents.md`

   Create `frontend/` and `backend/` directories if they do not exist yet.

6. Confirm to the user:
```
CLAUDE.md created.
progress.md initialized.
.gitignore updated — SPL files excluded, README.md and progress.md kept.
agents.md files created for root, frontend/, backend/, and tests/.
Ready to start coding. Beginning Task 1.
```

7. Begin implementation — Task 1 from `planning.md` — using `prompts/03-implementation.md` and `prompts/05-tdd.md`.

---

## Post-approval: session start with existing code

When a new session starts on a project that already has code:

1. Read `CLAUDE.md` (auto-loaded).
2. Read `progress.md → ## Context Snapshot` — single block: done features + files, active task, contracts, decisions, gaps. **Do not open any source file to orient yourself.**
3. Read `progress.md → ## Module Map` if you need to understand module dependencies.
4. Read `planning.md` to confirm the active task.
5. Run `index_folder <project_root>` via faststack-mcp.
4. If the user says "process idea.md", handle new entries per the table below.
5. Otherwise, resume the active task from `planning.md`.

---

## Post-approval: processing new idea.md entries during development

After "Plan approved" and coding has started, idea.md is still the input file.
New entries after approval are handled the same way — but the action depends on type:

| Entry type | Action |
|------------|--------|
| New feature | Add tasks to planning.md, present summary, wait for "Plan approved" before coding |
| Change to existing | Update affected tasks in planning.md, present summary, wait for "Plan approved" |
| Bug | Use `prompts/04-debugging.md` immediately — no approval needed |
| Rule / constraint | Update relevant `rules/` file immediately, update CLAUDE.md if needed |
| Architecture decision | Update CLAUDE.md + progress.md architecture snapshot immediately |
| Question | Answer directly, log any gaps in progress.md |
