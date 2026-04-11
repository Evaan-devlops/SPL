# Planning Prompt

Create an implementation plan as small, testable tasks.

For each task include:

1. Objective

- What outcome this task delivers.

2. Files to create/update
- Exact file paths.

3. Dependencies
- Prior tasks or modules this task needs.

4. Verification
- Commands to run.
- Expected behavior/results.

5. Done criteria
- Conditions that must be true before marking done.

Planning rules:

- Keep tasks vertically sliceable where possible.
- Limit each task to a clear deliverable.
- Include env/config/docs updates in the same plan.
- Include at least one integration check task.
- Include a final review task against done criteria.

Output structure:

1. Milestones
2. Task list
3. Risks and mitigations
4. Verification matrix

---

## CLAUDE.md generation (mandatory output of planning)

At the end of every planning output, generate a `CLAUDE.md` file for the project root.

This file will be auto-loaded by Claude Code at the start of every session. It must contain:

1. **Project name and purpose** — one sentence
2. **Stack** — frontend, backend, data layer (if any), AI/RAG/agents (if any)
3. **Active rules** — reference to all mandatory SPL rule files
4. **Key project facts** — ports, API prefix, main modules, env file locations
5. **progress.md reminder** — must be maintained continuously

### CLAUDE.md template

```markdown
# [Project Name]

[One sentence describing what this application does.]

## Stack

- Frontend: React + TypeScript + Vite + Tailwind — `frontend/`
- Backend: FastAPI — `backend/`
- Data: [describe or "None"]
- AI / RAG / Agents: [describe or "None"]

## SPL rules

**Rule routing:** `SPL/rules/rule-manifest.md` — authoritative table of which rules belong to which agent and when to load them.

### Core rules — always load at session start

These are small and universal. Read them once before any work:

- SPL/prompts/00-system.md
- SPL/rules/coding-standards.md
- SPL/rules/api-contracts.md
- SPL/rules/done-criteria.md

### On-demand rules — load only when the task type matches

Do NOT load these at session start. Read the relevant file only when you are about to do that type of work.
See `SPL/rules/rule-manifest.md` for the full routing table per agent type.

| When you are about to... | Read this file |
|--------------------------|----------------|
| Write any backend code | `SPL/rules/backend-architecture-rules.md` |
| Write or modify Tailwind classes in any component | `SPL/rules/tailwind-rules.md` |
| Implement lazy loading, streaming UI, error surface, or fake backend | `SPL/rules/frontend-ux-rules.md` |
| Write API call functions, HTTP client, or feature API modules | `SPL/rules/http-layer-rules.md` |
| Write or modify a Zustand store | `SPL/rules/zustand-rules.md` |
| Need exact backend code shapes (routes, services, DI) | `SPL/docs/fastapi-pattern.md` |
| Need exact frontend HTTP/API layer code shapes | `SPL/docs/http-layer-pattern.md` |
| Need exact React component/hook/store code shapes | `SPL/docs/react-pattern.md` |
| Adding auth, handling user→LLM input, or adding any new endpoint | `SPL/rules/security-rules.md` |
| Writing DB queries, LLM service calls, or embedding pipelines | `SPL/rules/performance-rules.md` |
| Adding or modifying any LLM/RAG/agent feature | `SPL/docs/ai-app-checklist.md` |
| Before any production deploy | `SPL/docs/deployment-checklist.md` |

## Project facts

- Backend runs on: `http://localhost:8000`
- Frontend runs on: `http://localhost:5173`
- API prefix: `/api/v1`
- Backend env: `backend/.env`
- Frontend env: `frontend/.env`
- Main backend modules: [list from discovery]
- Main frontend pages: [list from discovery]

## Development tracking

- Maintain `progress.md` at the project root continuously.
- Update it after every meaningful coding step.
- It tracks the full application — not SPL or faststack-mcp.

## Input

- `idea.md` is the single place for all new ideas, changes, bugs, rules, and questions.
- Write in plain natural language. Say **"process idea.md"** when ready for Claude to act.
- Claude uses `SPL/prompts/10-idea-processor.md` to handle each entry.
```

Populate all fields from the discovery output before presenting the plan.

---

## Handoff signal

After presenting the plan and CLAUDE.md, wait.

Do not write any code until the user says:

> **"approved planning.md"**

When you receive "approved planning.md":
1. Save `CLAUDE.md` to the project root.
2. Initialize `progress.md` at the project root using `docs/progress-template.md`. Fill in the Application Overview and Architecture snapshot from the discovery and plan.
3. Initialize `idea.md` at the project root using `docs/idea-template.md`. Set the project name at the top.
4. Begin Phase 3 — TDD + Implementation — starting from Task 1.
