# Superpowers Lite (SPL)

A prompt-and-rules framework for building full-stack AI applications with Claude Code.

**Stack:** React + TypeScript + Vite + Tailwind · FastAPI · optional data layer

SPL contains no code — only markdown prompts, rules, and templates that tell Claude Code exactly how to plan, build, test, review, and verify your application. It always runs paired with **faststack-mcp**, which lets Claude navigate your codebase without reading files blindly.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Start a new project — step by step](#start-a-new-project--step-by-step)
4. [Daily workflow](#daily-workflow)
5. [How Claude builds — phases](#how-claude-builds--phases)
6. [Sub-agent system](#sub-agent-system)
7. [File reference](#file-reference)

---

## Prerequisites

- [Claude Code](https://claude.ai/code) installed and running
- Python 3.11+ (for faststack-mcp)
- Node.js 20+ (for frontend projects)

---

## Installation

### 1. Clone SPL

```bash
git clone https://github.com/Evaan-devlops/SPL.git
```

Keep this folder somewhere permanent — **do not copy it into each project**. All projects point to one shared SPL folder.

To update SPL:

```bash
cd SPL
git pull origin main
```

Run this before starting a new project to get the latest rules.

---

### 2. Install faststack-mcp

```bash
pip install "git+https://github.com/Evaan-devlops/faststack-mcp.git"
```

Add to your Claude Code MCP config (`~/.claude/mcp_config.json` or equivalent):

```json
{
  "mcpServers": {
    "faststack": {
      "command": "faststack-mcp"
    }
  }
}
```

Restart Claude Code after adding this.

---

## Start a new project — step by step

### Step 1 — Create your project folder

Replace `my-app` with your actual project name:

```
mkdir my-app
cd my-app
```

---

### Step 2 — Copy and fill in CLAUDE.md

```bash
cp /path/to/SPL/templates/CLAUDE.md ./CLAUDE.md
cp C:/Users/91997/superpower/SPL/templates/CLAUDE.md ./CLAUDE.md
```

Open `CLAUDE.md` and fill in the four placeholders at the top:

```
Name:        your-project-name   ← replace with your actual project name
Database:    PostgreSQL          ← or SQLite / none
AI provider: Anthropic           ← or OpenAI / none
SPL path:    /path/to/SPL        ← absolute path to your SPL folder
```

**This is the only setup step.** CLAUDE.md is auto-loaded by Claude Code at every session start. It tells Claude the project stack, where SPL lives, and what to do at each workflow stage. You never need to manually tell Claude where SPL is again.

---

### Step 3 — Write your idea in idea.md

Copy the idea template:

```bash
cp /path/to/SPL/docs/idea-template.md ./idea.md
cp C:/Users/91997/superpower/SPL/docs/idea-template.md ./idea.md
```

Open `idea.md` and write in plain language — no structure required:

```
I want to build a document chat app.
Users upload a PDF, ask questions, get answers sourced from the document.
No login needed for now.
```

Write as much or as little as you know. You can refine it later.

---

### Step 4 — Open the project in Claude Code

Open your project folder as the working directory in Claude Code.
CLAUDE.md loads automatically. No further setup needed.

---

### Step 5 — Say "process idea.md"

```
process idea.md
```

Claude reads `idea.md`, runs the idea processor, and creates `planning.md` in your project folder.

`planning.md` contains:
- Feature breakdown by lane (Frontend / Backend / Data)
- API contracts (method, path, request/response shape)
- Task list with exact file paths and done criteria
- Risk flags

---

### Step 6 — Review planning.md and iterate

Read `planning.md`. If something is wrong or missing:
1. Edit `idea.md` — add requirements, change scope, clarify details
2. Say `process idea.md` again
3. Claude updates `planning.md`

Repeat until the plan looks right.

```
idea.md  →  "process idea.md"  →  planning.md  →  review
   ↑                                                   |
   └─────────── edit and refine ──────────────────────┘
                        ↓ when satisfied
                "approved planning.md"
```

---

### Step 7 — Say "approved planning.md"

```
approved planning.md
```

Claude will:
1. Index your project with faststack-mcp (`index_folder`)
2. Create `progress.md` (your full development log)
3. Start implementing from Task 1 in `planning.md`

Your project folder will look like this:

```
your-project-name/
  CLAUDE.md          ← auto-loaded every session (you filled this in)
  idea.md            ← your input file — edit anytime
  planning.md        ← task plan — review before approving
  progress.md        ← full development log — maintained by Claude
  frontend/          ← React app
  backend/           ← FastAPI app
```

---

### Step 8 — Watch it build

Claude implements each task in `planning.md` using this pipeline:

```
Write tests first (RED) → implement to pass (GREEN) → refactor → verify
→ self-review (09-code-review.md) → update progress.md → next task
```

For large tasks (3+ files or a complete feature layer), Claude spawns sub-agents — one per layer — to keep work scoped and context clean.

Every 3 milestones, Claude stops and outputs:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
3 MILESTONES DONE — TYPE /compact NOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Type `/compact` when you see this. It compresses conversation history using `progress.md` as the memory anchor, keeping Claude fast on long sessions.

---

## Daily workflow

After "approved planning.md", your main interaction point is `idea.md`.

**Each session:**

1. Open project in Claude Code — CLAUDE.md loads automatically
2. Write anything new in `idea.md`:
   - A new feature: *"Add user authentication with JWT"*
   - A change: *"Make the upload limit 50MB instead of 10MB"*
   - A bug: *"The PDF parser crashes on scanned PDFs"*
   - A question: *"How does the retrieval pipeline work?"*
3. Say `process idea.md`
4. For new features/changes: Claude updates `planning.md`, you review, say `approved planning.md` to build
5. For bugs: Claude debugs and fixes directly
6. For questions: Claude answers from `progress.md` and code — no file browsing

Processed entries are marked `[processed — date]` in `idea.md` and never deleted, giving you a full history of your decisions.

**Resuming after a break:**

Claude reads `progress.md → Current State` and `Resume Point` to restore full context — no need to re-explain what was built. This is the purpose of `progress.md`.

---

## How Claude builds — phases

These happen automatically. Understanding them helps you know what Claude is doing.

---

### Phase 1 — Idea processing

Triggered by: `process idea.md`

Claude reads `idea.md` and produces `planning.md` with:
- Feature goal and exact inputs/outputs
- Lane breakdown (FE / BE / DATA)
- API contracts (endpoint, request shape, response shape)
- Task list with file paths, dependencies, and done criteria
- Risk flags and mitigations

Prompt: `prompts/10-idea-processor.md`

---

### Phase 2 — TDD + Implementation

Triggered by: `approved planning.md`

For each task:
1. **RED** — write a failing test that defines the expected behavior
2. **GREEN** — write the minimal implementation that makes it pass
3. **IMPROVE** — refactor without changing behavior
4. **VERIFY** — run coverage, target ≥ 80% on changed code

Then: self-review against `prompts/09-code-review.md` and update `progress.md`.

Prompt: `prompts/03-implementation.md`, `prompts/05-tdd.md`

---

### Phase 3 — Code review (after every implementation)

Claude checks its own work before reporting done:
- Is this the minimal implementation? Any dead code, unused imports, debug statements?
- Architecture compliance: thin route handlers, no fetch outside client.ts, etc.
- Typing: all parameters, returns, and API shapes typed — no `any`
- Failure handling: every async path covered, no silent swallows
- Security: no hardcoded secrets, user input sanitized, LLM endpoints authenticated
- Performance: no N+1 queries, LLM calls not in loops, debounce on user-input triggers

Each issue flagged as `MUST FIX` (blocks done) / `SHOULD FIX` / `NOTE`.

Prompt: `prompts/09-code-review.md`

---

### Phase 4 — Verification

Before any task is marked done, Claude verifies:

**Backend:** `ruff check app/ && mypy app/` — zero errors
**Frontend:** `tsc --noEmit` — zero errors
**Tests:** `pytest tests/ -x --tb=short` + `npx vitest run` — all pass, coverage ≥ 80%

No task is done without all applicable checks passing.

---

### Phase 5 — Debugging

Triggered by: describing a bug in `idea.md` or directly

Claude:
1. Reproduces the issue with exact steps and input
2. Isolates the failing layer (FE / API client / BE service / external provider)
3. Fixes the root cause — not the symptom
4. Writes a regression test
5. Logs any risky areas found in `progress.md`

Prompt: `prompts/04-debugging.md`

---

## Sub-agent system

For large tasks, Claude spawns scoped sub-agents instead of doing everything in one context window. This keeps each agent focused and the orchestrator context clean.

**When sub-agents are spawned:**
- Task touches 3+ files in one layer, OR covers a complete feature layer
- Work is fully scoped to one folder: `frontend/`, `backend/`, or `tests/`

**Sub-agents available:**

| Agent | Folder | Rules file |
|-------|--------|------------|
| Frontend | `frontend/` | `templates/agent-system/frontend-agents.md` |
| Backend | `backend/` | `templates/agent-system/backend-agents.md` |
| Tests | `tests/` | `templates/agent-system/tests-agents.md` |
| Cross-cutting | project root | `templates/agent-system/agents.md` |
| Review (critical tasks) | read-only | `templates/agent-system/review-agents.md` |

Tasks marked `Critical: Yes` in `planning.md` (auth, LLM endpoints, payment flows) get an independent review agent after implementation. The orchestrator cannot proceed until it returns `VERDICT: APPROVED`.

Full orchestration rules: `templates/agent-system/CLAUDE-orchestration-section.md`

---

## File reference

### Prompts — when Claude uses each one

| File | Triggered by |
|------|-------------|
| `prompts/00-system.md` | Session start — core rules, faststack-mcp protocol, progress.md structure |
| `prompts/01-discovery.md` | Built into idea processing — feature scoping |
| `prompts/02-planning.md` | Built into idea processing — task plan format |
| `prompts/03-implementation.md` | After `approved planning.md` |
| `prompts/04-debugging.md` | Bug reports |
| `prompts/05-tdd.md` | Every new feature or bug fix |
| `prompts/06-rag.md` | RAG features only |
| `prompts/07-agent.md` | LLM agent features only |
| `prompts/08-verify.md` | Before marking any task done |
| `prompts/09-code-review.md` | After every implementation, before reporting done |
| `prompts/10-idea-processor.md` | Every `process idea.md` |

---

### Rules — loaded on-demand, not at every session start

| File | Load when... |
|------|-------------|
| `rules/coding-standards.md` | Always active — clean code, minimal code, layer standards |
| `rules/done-criteria.md` | Always active — checklist before any task is done |
| `rules/api-contracts.md` | Always active — error shape, versioned prefix, contract sync |
| `rules/naming.md` | Always active — file, folder, function naming |
| `rules/env-rules.md` | Always active — no secrets committed, `.env.example` updated |
| `rules/backend-architecture-rules.md` | Writing any backend code |
| `rules/security-rules.md` | Auth, LLM endpoints, any new endpoint |
| `rules/performance-rules.md` | DB queries, LLM calls, embedding pipelines |
| `rules/tailwind-rules.md` | Writing or modifying Tailwind classes |
| `rules/frontend-ux-rules.md` | Streaming UI, lazy loading, error surfaces |
| `rules/http-layer-rules.md` | API call functions, HTTP client, feature API modules |
| `rules/zustand-rules.md` | Zustand stores |
| `rules/rag-rules.md` | RAG features only |
| `rules/agent-rules.md` | LLM agent features only |

---

### Docs and templates

| File | Purpose |
|------|---------|
| `templates/CLAUDE.md` | **Copy this to every new project root** — the entry point for the whole system |
| `docs/idea-template.md` | Copy to project as `idea.md` when starting |
| `docs/planning-template.md` | Format for `planning.md` — generated by Claude |
| `docs/progress-template.md` | Format for `progress.md` — initialized on `approved planning.md` |
| `docs/fastapi-pattern.md` | FastAPI code shapes — feature-grouped structure, route/service/schema examples |
| `docs/react-pattern.md` | React folder structure, hard rules, pointer to http-layer-pattern |
| `docs/http-layer-pattern.md` | Full HTTP client, feature API module, Zustand store code shapes |
| `docs/rag-pattern.md` | RAG pipeline implementation reference |
| `docs/agent-pattern.md` | Agent orchestration patterns reference |
| `docs/app-template.md` | Full-stack project template guide |
| `docs/ai-app-checklist.md` | AI application readiness checklist |
| `docs/deployment-checklist.md` | Deployment readiness checklist |

---

## License

MIT
