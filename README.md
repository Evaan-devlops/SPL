# Superpowers Lite

A lightweight, prompt-and-rules framework for building full-stack AI applications with Claude Code.

**Stack:** React + TypeScript + Vite + Tailwind (frontend) · FastAPI (backend) · optional data layer

It contains no code — only markdown prompts, rules, and templates that tell Claude Code exactly how to build, test, review, and verify your application.

---

## Table of Contents

1. [Setup](#setup)
2. [How to develop an application](#how-to-develop-an-application)
3. [What to feed Claude — by scope](#what-to-feed-claude--by-scope)
4. [Mandatory vs optional — quick reference](#mandatory-vs-optional--quick-reference)
5. [Prompt files reference](#prompt-files-reference)
6. [Rule files reference](#rule-files-reference)

---

## Setup

### Step 1 — Get superpowers-lite

Clone this repo once. You reference it from every project — do not copy it into each project.

```bash
git clone https://github.com/Evaan-devlops/mcp.git superpowers-lite
```

Or install via pip if you are also using faststack-mcp:

```bash
pip install "git+https://github.com/Evaan-devlops/mcp.git"
```

### Step 2 — Set up a new project

Create your project folder. Then tell Claude Code to use this framework:

```text
Read all files in superpowers-lite/prompts/ and superpowers-lite/rules/ before doing any work.
Start with prompts/00-system.md.
My project is at: [your project path]
```

Claude will now follow the framework's rules for every action in this session.

### Step 3 — Your three project root files (auto-created on "Plan approved")

When you say **"Plan approved"** at the end of planning, Claude automatically creates three files at your application root. You do not create these manually.

| File | Purpose | Template |
|------|---------|----------|
| `CLAUDE.md` | Auto-loaded every session — stack, rules, project facts | Generated from planning output |
| `progress.md` | Tracks full application development — architecture, features, risks, gaps | `docs/progress-template.md` |
| `idea.md` | Your only input file — write anything in plain language, say "process idea.md" to act | `docs/idea-template.md` |

**`idea.md` is your only interaction point — before and after coding starts.**

The flow:
```
idea.md  →  "process idea.md"  →  planning.md  →  review  →  edit idea.md  →  repeat
                                                                     ↓
                                                             "Plan approved"
                                                                     ↓
                                              CLAUDE.md + progress.md created → coding starts
```

- Write raw ideas in `idea.md` in plain language
- Claude generates/updates `planning.md` — the structured task plan you review
- Refine `idea.md` and reprocess as many times as needed until `planning.md` is right
- `CLAUDE.md` is only created after you approve — never before
- After coding starts, new entries in `idea.md` still work the same way

### Step 4 — Confirm Claude has loaded the framework

Ask Claude:

```text
Summarize the rules from superpowers-lite before we start.
```

If Claude can summarize the stack, lanes, coding standards, and done criteria correctly, you are ready to build.

---

## How to develop an application

Use these phases in order. Each phase maps to a specific prompt file. Feed Claude the relevant prompt before starting that phase.

---

### Phase 1 — Discovery (mandatory, before any code)

**Purpose:** Define exactly what you are building before Claude writes a single line.

**Feed Claude:**
```text
Use prompts/01-discovery.md and answer all sections for this feature: [describe feature]
```

**What it produces:**
- Feature goal and exact inputs/outputs
- All pages, UI states, and user flows
- API contracts (method, path, request/response shape)
- WebSocket/streaming message format (if applicable)
- Error cases per layer
- LLM/RAG/agent boundaries (if applicable)
- All env vars needed
- File plan grouped by lane (FE / BE / DATA)

**Do not skip this.** If discovery is incomplete, Claude will make assumptions that cost you rework.

---

### Phase 2 — Planning (mandatory, before any code)

**Purpose:** Break the feature into small, verifiable tasks with exact file paths. Also generates `CLAUDE.md` for the project.

**Feed Claude:**
```text
Use prompts/02-planning.md to create a task plan for what we defined in discovery.
```

**What it produces:**
- Milestones
- Task list — each task has: objective, exact files, dependencies, verification commands, done criteria
- Risk and mitigation notes
- Verification matrix
- `CLAUDE.md` — auto-generated for your project root, pre-filled from discovery output

**Review the plan.** When you are happy with it, say:

> **"Plan approved"**

Claude will then: save `CLAUDE.md` to the project root, initialize `progress.md`, and start Phase 3 — Task 1.

---

### Phase 3 — TDD + Implementation (mandatory)

Run these two prompts together for every task.

#### 3a — Test-driven development

**Feed Claude:**
```text
Use prompts/05-tdd.md. For task [X], write the failing test first before any implementation.
```

Cycle: RED (failing test) → GREEN (minimal implementation) → IMPROVE (refactor) → VERIFY (80%+ coverage).

#### 3b — Implementation

**Feed Claude:**
```text
Use prompts/03-implementation.md to implement task [X].
```

Claude must:
- Use exact file paths
- Keep code minimal, typed, and error-handled
- Update `.env.example` if new env vars are added
- Update `progress.md` after each meaningful step

**Claude updates `progress.md` continuously during this phase — not at the end.**

---

### Phase 4 — Debugging (when issues arise)

**Feed Claude:**
```text
Use prompts/04-debugging.md. The issue is: [describe exact symptom, input, expected vs actual]
```

**What it produces:**
- Reproduction steps
- Root cause isolated to exact layer (FE / BE / external provider)
- Small, targeted fix
- Regression check (test or verification command)
- Any risky areas found during debugging → logged to `progress.md`

---

### Phase 5 — Code Review (mandatory, after implementation)

**Feed Claude:**
```text
Use prompts/09-code-review.md. Review what was just implemented.
```

**What it checks:**
- Is this the smallest solution?
- Any unnecessary files, classes, hooks, or services?
- Duplicate logic or transforms?
- Typing gaps?
- Unguarded failure paths?
- Files or functions over size limits?

Each issue is flagged as MUST FIX / SHOULD FIX / NOTE.

---

### Phase 6 — Verification and Done (mandatory)

**Feed Claude:**
```text
Use prompts/08-verify.md and rules/done-criteria.md. Verify this task is complete.
```

**What it checks:**
- Frontend starts (`npm run dev`)
- Backend starts (FastAPI)
- Health endpoint responds
- API contracts match between FE and BE
- No secrets committed
- `.env.example` updated
- `progress.md` is current with all changes, extra features, and risky areas
- Tests pass and coverage is at 80%+

**Task is not done until all applicable criteria pass.**

---

## What to feed Claude — by scope

This section tells you exactly which files to point Claude to depending on what you are working on.

---

### Overall application (always feed these)

These apply to every session, every feature, every project.

| When | Feed Claude |
|------|-------------|
| Session start | `prompts/00-system.md` |
| Before any feature | `prompts/01-discovery.md` |
| Before coding | `prompts/02-planning.md` |
| During coding | `prompts/03-implementation.md` |
| After coding | `prompts/09-code-review.md` |
| Before marking done | `prompts/08-verify.md`, `rules/done-criteria.md` |
| Always active | `rules/coding-standards.md`, `rules/env-rules.md`, `rules/naming.md` |
| Always maintained | `progress.md` (project root) |

---

### Backend specific

Feed these when working on FastAPI routes, services, schemas, or any backend logic.

| What | Feed Claude |
|------|-------------|
| Route / service architecture | `rules/backend-rules.md` |
| Request / response schema | `rules/api-contracts.md` |
| FastAPI patterns reference | `docs/fastapi-pattern.md` |
| Python coding standards | `rules/coding-standards.md` (FastAPI / Python section) |

**Key backend rules enforced:**
- Thin route handlers — business logic in services only
- Pydantic at all boundaries
- Provider-specific code isolated in `app/ai/providers/`
- Structured error responses and centralized logging
- Health endpoint at `/api/v1/health`

---

### Frontend specific

Feed these when working on React components, hooks, API client, state, or UI.

| What | Feed Claude |
|------|-------------|
| Component / hook architecture | `rules/ui-rules.md` |
| API contract sync | `rules/api-contracts.md` |
| React patterns reference | `docs/react-pattern.md` |
| TypeScript / Tailwind standards | `rules/coding-standards.md` (React / TypeScript / Tailwind section) |

**Key frontend rules enforced:**
- Strict TypeScript — no `any`
- Loading, empty, and error states required for every async path
- Business logic in hooks/services, not components
- Central typed API client — no inline fetch calls in components
- Env access only through `src/lib/env.ts`

---

### Data layer (optional — only when your project needs it)

Feed these only if your feature involves a database, SQL, JSON/JSONL ingestion, or file storage.

| What | Feed Claude |
|------|-------------|
| SQL / migration patterns | `rules/coding-standards.md` (SQL / JSON / WebSocket section) |
| App template with data | `docs/app-template.md` |

**Key data rules enforced:**
- Explicit schemas and constraints
- Migrations are one-direction — never modify existing migration files
- Validate all incoming and outgoing payloads at the boundary
- Isolate stream parsing logic — independently testable

---

### RAG (optional — only if your project uses retrieval-augmented generation)

| What | Feed Claude |
|------|-------------|
| RAG pipeline design | `prompts/06-rag.md` |
| RAG implementation rules | `rules/rag-rules.md` |
| RAG patterns reference | `docs/rag-pattern.md` |

**Key RAG rules enforced:**
- Ingestion, chunking, embedding, retrieval, and prompt building are separate modules
- Embedding provider isolated behind an interface
- Retrieval response includes citation-ready metadata
- Chunk size and overlap are config-driven, not hardcoded

---

### Agents (optional — only if your project uses LLM agents or ReAct loops)

| What | Feed Claude |
|------|-------------|
| Agent workflow design | `prompts/07-agent.md` |
| Agent guardrail rules | `rules/agent-rules.md` |
| Agent patterns reference | `docs/agent-pattern.md` |
| LLM/RAG/Agent standards | `rules/coding-standards.md` (LLM / RAG / Agent section) |

**Key agent rules enforced:**
- Tool registry — only declared tools can be called
- Hard iteration cap on every agent run
- Every tool call is logged with result and latency
- Provider-specific LLM code never in orchestration layer
- Prompts/templates stored as versioned files

---

## Mandatory vs optional — quick reference

### Mandatory for every project and every feature

| File | When to use |
|------|-------------|
| `prompts/00-system.md` | Every session start |
| `prompts/01-discovery.md` | Before any coding |
| `prompts/02-planning.md` | Before any coding |
| `prompts/03-implementation.md` | During implementation |
| `prompts/05-tdd.md` | Every feature or bug fix |
| `prompts/09-code-review.md` | After implementation |
| `prompts/08-verify.md` | Before marking done |
| `rules/done-criteria.md` | Before marking done |
| `rules/coding-standards.md` | Always active |
| `rules/backend-rules.md` | Always active (BE always exists) |
| `rules/ui-rules.md` | Always active (FE always exists) |
| `rules/api-contracts.md` | Always active |
| `rules/env-rules.md` | Always active |
| `rules/naming.md` | Always active |
| `progress.md` | Always maintained |

### Mandatory only when the feature needs it

| File | When to use |
|------|-------------|
| `prompts/04-debugging.md` | When a bug or error occurs |
| `prompts/06-rag.md` + `rules/rag-rules.md` | Only if RAG is involved |
| `prompts/07-agent.md` + `rules/agent-rules.md` | Only if agents are involved |
| Data layer rules (in `coding-standards.md`) | Only if a data layer exists |

---

## Prompt files reference

| File | Phase | Purpose |
|------|-------|---------|
| `prompts/00-system.md` | Always | Stack, lanes (FE/BE/DATA), non-negotiable rules, progress.md requirement |
| `prompts/01-discovery.md` | Phase 1 | Feature goal, inputs/outputs, API contracts, WebSocket format, error cases, LLM/RAG/agent boundaries |
| `prompts/02-planning.md` | Phase 2 | Small verifiable tasks with exact file paths, verification steps, acceptance criteria |
| `prompts/03-implementation.md` | Phase 3 | Implement tasks — minimal, typed, error-handled, progress.md updated as you go |
| `prompts/04-debugging.md` | Phase 4 | Reproduce → isolate → root cause → fix → regression check → log risks |
| `prompts/05-tdd.md` | Phase 3 | RED → GREEN → IMPROVE → VERIFY — tests before implementation |
| `prompts/06-rag.md` | Optional | RAG pipeline — ingestion, chunking, retrieval, prompt building, citations |
| `prompts/07-agent.md` | Optional | Agent workflow — orchestrator, tool registry, iteration limits, observability |
| `prompts/08-verify.md` | Phase 6 | Verify scope, FE/BE/env/contract/AI integrity, progress.md current |
| `prompts/09-code-review.md` | Phase 5 | Smallest solution, duplication, abstraction, typing gaps, failure handling |

---

## Rule files reference

| File | Scope | Purpose |
|------|-------|---------|
| `rules/coding-standards.md` | All | Layer-by-layer standards: General, FastAPI, React/TS/Tailwind, SQL/WebSocket, LLM/RAG/Agent |
| `rules/done-criteria.md` | All | Checklist that must pass before any task is done |
| `rules/backend-rules.md` | Backend | Thin handlers, service layer, provider isolation, health endpoint, CORS, error handling |
| `rules/api-contracts.md` | BE + FE | Pydantic + TypeScript schema discipline, error shape, versioned prefix, contract sync |
| `rules/ui-rules.md` | Frontend | Tailwind structure, reusable components, loading/empty/error states, accessibility |
| `rules/env-rules.md` | All | No secrets committed, `.env.example` always updated, centralized settings module |
| `rules/naming.md` | All | File, folder, component, hook, service, schema naming conventions |
| `rules/agent-rules.md` | Optional | Tool registry, loop guardrails, observability, failure safety |
| `rules/rag-rules.md` | Optional | Chunking config, metadata, embedding isolation, retriever separation, citations |

---

## Docs and templates reference

| File | Purpose |
|------|---------|
| `docs/progress-template.md` | Template for `progress.md` — copy to project root at project start |
| `docs/fastapi-pattern.md` | FastAPI architecture reference |
| `docs/react-pattern.md` | React component and hook patterns reference |
| `docs/rag-pattern.md` | RAG pipeline implementation reference |
| `docs/agent-pattern.md` | Agent orchestration patterns reference |
| `docs/app-template.md` | Full-stack app structure template |
| `docs/ai-app-checklist.md` | AI application readiness checklist |
| `docs/deployment-checklist.md` | Deployment readiness checklist |

---

## License

MIT (see `LICENSE`).
