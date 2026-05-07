# Rule Manifest — Scoping and Loading

This is the authoritative routing table for all SPL rule files.

**Orchestrator use:** When building a sub-agent prompt, include ONLY the rules listed for that agent's scope.
Never paste rules from another layer into a sub-agent prompt — even if they seem relevant.

**Sub-agent use:** Do not load on-demand rules at session start. Read the rule file only immediately before
writing the code type that triggers it. The trigger column tells you exactly when.

---

## Scope key

| Symbol | Meaning |
|--------|---------|
| **BE** | Backend sub-agent only |
| **FE** | Frontend sub-agent only |
| **Tests** | Tests sub-agent only |
| **Orch** | Orchestrator (main agent) only |
| **All** | Every agent and the orchestrator |

## Load timing key

| Timing | Meaning |
|--------|---------|
| **always** | Include in the agent's system prompt / paste at session start |
| **on-demand** | Agent reads the file only when the trigger condition is met |

---

## Rule file routing table

| Rule file | Scope | Timing | Trigger (for on-demand) |
|-----------|-------|--------|-------------------------|
| `rules/orientation-layer.md` | All | **always** | — (universal discipline: memory anchor, file reads, validation gates, versioning) |
| `rules/coding-standards.md` | All | always | — |
| `rules/done-criteria.md` | All | always | — |
| `rules/naming.md` | All | on-demand | Creating a new file or directory |
| `rules/api-contracts.md` | Orch | always | — |
| `rules/env-rules.md` | Orch, BE | on-demand | Adding or renaming any environment variable |
| `rules/backend-architecture-rules.md` | BE (FastAPI/Python) | on-demand | Writing any FastAPI route, service, Pydantic schema, or SQLAlchemy model |
| `rules/bun-fastify-backend-rules.md` | BE (Fastify/Bun) | on-demand | Writing any Fastify handler, service, Zod schema, or postgres.js repository |
| `rules/security-rules.md` | BE, Orch | on-demand | Adding auth, any endpoint that calls an LLM, handling user input that reaches LLM, new public endpoint |
| `rules/performance-rules.md` | BE | on-demand | Writing DB queries, LLM service calls, or embedding pipelines |
| `rules/rag-rules.md` | BE | on-demand | Building or modifying a RAG pipeline or embedding store |
| `rules/tailwind-rules.md` | FE | on-demand | Writing or modifying Tailwind classes in any component |
| `rules/frontend-ux-rules.md` | FE | on-demand | Implementing lazy loading, streaming UI, error surface, fake backend, or password fields |
| `rules/http-layer-rules.md` | FE | on-demand | Writing API call functions, the HTTP client, or any feature API module |
| `rules/zustand-rules.md` | FE | on-demand | Writing or modifying a Zustand store |
| `rules/agent-rules.md` | BE (when building LLM agents) | on-demand | Building or modifying an LLM agent (tool registry, tool schemas, iteration limits, observability) |

---

## Agent prompt rules (what to include when building a sub-agent prompt)

### Backend sub-agent prompt

Always include:
- Full content of `templates/agent-system/backend-agents.md`
- Relevant sections from `rules/coding-standards.md`
- Applicable sections from `rules/done-criteria.md` (backend section only)

Never include in a BE prompt:
- `rules/tailwind-rules.md`
- `rules/frontend-ux-rules.md`
- `rules/http-layer-rules.md`
- `rules/zustand-rules.md`
- `docs/react-pattern.md`
- `docs/http-layer-pattern.md`

**Stack-specific:** The BE agent checks the project's `CLAUDE.md → Backend` line to determine stack.
- FastAPI/Python → reads `rules/backend-architecture-rules.md` + `docs/fastapi-pattern.md` on-demand.
- Fastify/Bun → reads `rules/bun-fastify-backend-rules.md` + `docs/fastify-bun-pattern.md` on-demand.

The BE agent reads on-demand rules itself — the orchestrator does NOT pre-paste them.

### Frontend sub-agent prompt

Always include:
- Full content of `templates/agent-system/frontend-agents.md`
- Relevant sections from `rules/coding-standards.md`
- Applicable sections from `rules/done-criteria.md` (frontend + HTTP + Zustand sections only)

Never include in a FE prompt:
- `rules/backend-architecture-rules.md`
- `rules/performance-rules.md`
- `rules/rag-rules.md`
- `docs/fastapi-pattern.md`

The FE agent reads on-demand rules itself — the orchestrator does NOT pre-paste them.

### Tests sub-agent prompt

Always include:
- Full content of `templates/agent-system/tests-agents.md`
- Applicable sections from `rules/done-criteria.md` (performance + security sections — for knowing what to test for)

Never include in a Tests prompt:
- `rules/backend-architecture-rules.md`
- `rules/tailwind-rules.md`
- `rules/zustand-rules.md`
- `docs/fastapi-pattern.md`
- `docs/react-pattern.md`

### Root sub-agent prompt

Always include:
- Full content of `templates/agent-system/agents.md`

Never include in a root prompt:
- Layer-specific rules (`backend-architecture-rules.md`, `tailwind-rules.md`, `zustand-rules.md`, etc.)
- The root agent handles cross-cutting tasks only — no feature implementation.

### Orchestrator

Reads at session start:
- `rules/api-contracts.md` — contract shape and error format
- `rules/coding-standards.md` — baseline quality
- `templates/agent-system/CLAUDE-orchestration-section.md` — spawn rules, pre-spawn checklist, model selection

Reads on-demand:
- `rules/env-rules.md` — before designing any new env var
- `rules/security-rules.md` — before designing contracts involving auth or LLM endpoints
- `rules/naming.md` — before finalising any file path, route name, or env var name

---

## Enforcement notes

1. **The orchestrator is the gatekeeper.** It constructs sub-agent prompts. If it pastes a rule from the wrong layer, the sub-agent will follow it. Do not paste cross-layer rules.

2. **Sub-agents self-police on-demand.** Each agent file (`backend-agents.md`, `frontend-agents.md`, `tests-agents.md`) contains its own on-demand table. The agent reads the rule immediately before writing the code — not before starting the session.

3. **"Always" rules are short by design.** They are always-loaded because they are concise and universal. If a rule grows too large, split it: keep the universal part always-loaded, move the detailed reference to an on-demand section.

4. **If a rule file is not listed here, it is not a rule.** Docs (`docs/`) are reference patterns — they are on-demand only, never always-loaded, and never pasted into prompts wholesale.

5. **orientation-layer.md is the portability boundary.** If you change the stack (FastAPI → Fastify, React → Vue), you only need to replace the stack-specific rule files. The `orientation-layer.md` stays unchanged — it governs discipline, not implementation patterns. This is the abstraction layer that makes SPL portable.

   **Current supported backend stacks:**
   - FastAPI + Python → `rules/backend-architecture-rules.md` + `docs/fastapi-pattern.md`
   - Fastify + Bun + TypeScript → `rules/bun-fastify-backend-rules.md` + `docs/fastify-bun-pattern.md`

6. **Validation scripts are enforced, not optional.** `validate_progress.py` and `check_compliance.py` (both in `SPL/scripts/`) must pass after every milestone. They are the mechanical circuit breakers for the convention-based rules. Adding them to a post-task hook is recommended.
