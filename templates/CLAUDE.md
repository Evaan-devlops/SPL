# CLAUDE.md — Project Configuration

## Project

- **Name:** [project-name]
- **Frontend:** React + TypeScript + Vite + Tailwind — runs on `http://localhost:5173`
- **Backend:** [FastAPI — runs on `http://localhost:8000`] OR [Fastify (Bun) — runs on `http://localhost:8080`]
- **Backend folder:** [`backend/`] OR [`ts-backend/`]
- **API prefix:** `/api/v1` OR `/api`
- **Database:** [e.g. PostgreSQL / SQLite / none]
- **AI provider:** [e.g. Anthropic / OpenAI / none]
- **SPL_VERSION:** 1.2.0

> If SPL_VERSION differs from `cat SPL/VERSION`, run:
> `diff CLAUDE.md SPL/templates/CLAUDE.md` to see what rules changed and update this file.

---

## Required tooling

**This project always runs with SPL + faststack-mcp. Both are required.**

| Tool | Role |
|------|------|
| **SPL** (`progress.md` + rules + prompts) | What exists, where it is, what patterns to follow |
| **faststack-mcp** (`index_folder`, `get_symbol`, `search_symbols`) | Look inside files without reading them |

**Hard rule: the Read tool is for files you are about to edit — nothing else. faststack-mcp handles all exploration.**

SPL lives at: `[path-to-SPL]/` (set this to the absolute path on this machine)

---

## Workflow

### Stage 1 — Idea → Planning

**Trigger:** user says `process idea.md`

1. Read `idea.md` — the raw idea as written by the user.
2. Run `SPL/prompts/10-idea-processor.md` — refine the idea, identify lanes (FE / BE / DATA), draft API contracts, flag risks.
3. Write `planning.md` using `SPL/docs/planning-template.md` as the format.
4. Present a summary to the user. Do not start coding.

User then reviews `planning.md`, edits `idea.md` if needed, and iterates.
Repeat this stage until the user approves.

---

### Stage 2 — Approved → Implementation

**Trigger:** user says `approved planning.md`

1. Run `index_folder <project_root>` — faststack-mcp must be indexed before any lookup.
2. Read `progress.md → Current State` (create it from `SPL/docs/progress-template.md` if it doesn't exist yet).
3. Read `planning.md` — confirm active task, lane breakdown, API contracts, Critical flags.
4. Follow `SPL/prompts/03-implementation.md` for all implementation work.
5. Spawn sub-agents per the orchestration rules below when tasks are large enough.
6. Write tests first (TDD) — see `SPL/prompts/05-tdd.md`.
7. On completion: verify → self-review → update `progress.md`.

---

### Stage 3 — Ongoing development

**Trigger:** any follow-on feature or bug fix request

- Read `progress.md → Current State` and `Resume Point` first — do not explore source files to orient.
- Use faststack-mcp (`get_symbol`, `search_symbols`) for all code lookups.
- Follow the same implement → verify → review → update-progress pipeline as Stage 2.

---

## Validation scripts

Run after every milestone (both must exit 0 before task is done):

```bash
python SPL/scripts/validate_progress.py <project_root>
python SPL/scripts/check_compliance.py <project_root> --layer <fe|be|all>
```

For features with API endpoints:

```bash
python SPL/scripts/generate_contracts.py <project_root>
# then: cd frontend && npx tsc --noEmit
```

---

## SPL file map

| Need | File |
|------|------|
| **Universal agent discipline (always read)** | `SPL/rules/orientation-layer.md` |
| Core system rules + pre-coding protocol | `SPL/prompts/00-system.md` |
| Idea processing | `SPL/prompts/10-idea-processor.md` |
| Planning | `SPL/prompts/02-planning.md` |
| Implementation rules | `SPL/prompts/03-implementation.md` |
| TDD cycle | `SPL/prompts/05-tdd.md` |
| Debugging | `SPL/prompts/04-debugging.md` |
| Code review checklist | `SPL/prompts/09-code-review.md` |
| Final verify | `SPL/prompts/08-verify.md` |
| **Rule scoping — which rules belong to which agent** | `SPL/rules/rule-manifest.md` |
| Backend architecture (FastAPI/Python) | `SPL/rules/backend-architecture-rules.md` |
| Backend architecture (Fastify/Bun/TS) | `SPL/rules/bun-fastify-backend-rules.md` |
| Security rules | `SPL/rules/security-rules.md` |
| Performance rules | `SPL/rules/performance-rules.md` |
| Tailwind rules | `SPL/rules/tailwind-rules.md` |
| Frontend UX rules | `SPL/rules/frontend-ux-rules.md` |
| HTTP layer rules | `SPL/rules/http-layer-rules.md` |
| Zustand rules | `SPL/rules/zustand-rules.md` |
| FastAPI code shapes | `SPL/docs/fastapi-pattern.md` |
| Fastify/Bun code shapes | `SPL/docs/fastify-bun-pattern.md` |
| React code shapes | `SPL/docs/react-pattern.md` |
| HTTP layer code shapes | `SPL/docs/http-layer-pattern.md` |
| Progress template | `SPL/docs/progress-template.md` |
| Planning template | `SPL/docs/planning-template.md` |
| AI feature checklist (before any LLM feature is marked done) | `SPL/docs/ai-app-checklist.md` |
| Deployment checklist (before any production deploy) | `SPL/docs/deployment-checklist.md` |

**Load rule files on-demand only — not at session start.** Each rule file specifies when it applies.

---

## Orchestration rules

### Orchestrator role (always the main Claude Code instance)

The orchestrator is the only agent that:
- Reads root `progress.md` and designs API contracts
- Decides what each sub-agent will build before spawning it
- Passes cross-layer briefings: tells BE what FE will call, tells FE what BE returns
- Updates root `progress.md → API Contracts` after BE completes and BEFORE FE starts
- Never lets sub-agents design — they implement only

**Spawn order for a full-stack feature:**
1. Orchestrator writes contracts in root `progress.md`
2. Spawn BE sub-agent (with contracts + "FE will call you at these shapes")
3. BE reports → orchestrator updates `progress.md` with any contract changes
4. Spawn FE sub-agent (with confirmed contracts + "BE returns exactly these shapes")
5. FE reports → orchestrator updates root and frontend `progress.md`
6. Spawn Tests sub-agent if needed

### When to spawn a sub-agent

Spawn only when ALL of these are true:
- Task is scoped to one folder (`frontend/`, `backend/`, `tests/`)
- Task touches **3+ files** OR covers a complete feature layer
- Sub-agent can complete it without a cross-layer decision mid-task

Do NOT spawn for 1–2 file edits — handle inline.

Sub-agent rules:
- Frontend tasks → `SPL/templates/agent-system/frontend-agents.md`
- Backend tasks → `SPL/templates/agent-system/backend-agents.md`
- Test tasks → `SPL/templates/agent-system/tests-agents.md`
- Cross-cutting tasks → `SPL/templates/agent-system/agents.md`
- Critical task review → `SPL/templates/agent-system/review-agents.md`

Full orchestration rules: `SPL/templates/agent-system/CLAUDE-orchestration-section.md`

### Model selection

| Task | Model |
|------|-------|
| Orchestrator, all real code, debugging | `claude-sonnet-4-6` |
| Updating `progress.md`, config, boilerplate from exact spec | `claude-haiku-4-5` |

### Compact trigger

After every milestone, increment the counter in `progress.md → Current State`.
At 3 milestones — update all progress files, then output:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
3 MILESTONES DONE — TYPE /compact NOW
All progress files are current. Context is safe to compress.
After /compact, I will read progress.md → Current State to resume.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Stop. Do not continue until user runs `/compact`.

---

## Non-negotiable rules

These apply in every session regardless of stage:

- No secrets or API keys in source code, logs, or error responses — all config via `.env` + central config module.
- No `fetch()` outside `src/lib/http/client.ts` (frontend).
- **FastAPI:** No `os.getenv()` outside `app/core/config.py`. All routes have `response_model=`.
- **Fastify/Bun:** No `process.env` outside `src/config/config.ts`. All routes have `schema: { response: { 200: ... } }`.
- Route handlers are thin: validate → resolve deps → call service → return. No business logic.
- Provider errors caught in services, converted to domain errors (`HTTPException` / `AppError`) with user-safe messages.
- No raw SDK exceptions or stack traces in API responses.
- No git automation — do not push, pull, create branches, or manage worktrees.
- No code echoing in responses — write to files with tools, describe the change in one sentence.
- Update `progress.md` after every milestone. No "done" without a current `progress.md`.
