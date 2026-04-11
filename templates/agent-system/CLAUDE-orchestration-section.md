## Agent orchestration

The main agent owns the full feature request. Sub-agents own isolated, folder-scoped tasks.

---

### Model selection

| Task | Model | Reason |
|------|-------|--------|
| Orchestrator — architecture, planning, coordination | `claude-sonnet-4-6` | Full reasoning required |
| Writing source code — routes, services, components, hooks | `claude-sonnet-4-6` | Code quality: cleaner patterns, better edge case handling, more idiomatic output |
| Complex debugging — unexpected failures, non-obvious logic | `claude-sonnet-4-6` | Reasoning through failures |
| Tests for non-trivial logic | `claude-sonnet-4-6` | Easy to miss edge cases with Haiku |
| Updating `progress.md` files | `claude-haiku-4-5` | Pure structured write — zero reasoning needed |
| Config files, `.env.example`, simple boilerplate from exact spec | `claude-haiku-4-5` | Mechanical — spec is fully defined |
| Simple CRUD tests where pattern is fully specified | `claude-haiku-4-5` | Straightforward pattern following |

**Rule: use Haiku only when zero reasoning is required — structured file updates, config writes, boilerplate from an exact spec. Use Sonnet 4.6 for all real code.**

### Extended thinking

Extended thinking uses output tokens for internal reasoning. Keep it on where reasoning adds value — turn it off where the task is already fully specified.

| Scenario | Extended thinking | Reason |
|----------|-------------------|--------|
| Orchestrator — planning, breaking down features, API contract design | **On** | Reasoning improves plan quality |
| Orchestrator — architecture decisions, risk analysis | **On** | Non-obvious trade-offs need thinking |
| Sub-agent — implementing from a fully-specified task (files listed, spec clear) | **Off** | Spec already defines what to write — thinking adds tokens, not quality |
| Sub-agent — complex debugging, tracing unexpected test failure | **On** | Reasoning through failures needs it |
| Sub-agent — non-obvious business logic or security-sensitive code | **On** | Worth the cost |
| Sub-agent — updating progress.md, config files, boilerplate | **Off** | Purely mechanical — no reasoning needed |

**Default: orchestrator = on. Sub-agents = off unless debugging or complex logic.**

To control per sub-agent invocation, include in the prompt:
```
THINKING: off   ← for implementation from clear spec
THINKING: on    ← for debugging or complex logic
```

---

### When to spawn a sub-agent

**Spawn only when ALL of these are true:**
- Task is scoped to one folder (`frontend/`, `backend/`, `tests/`)
- Task touches **3+ files** OR covers a complete feature layer (all routes + schemas + service for one feature)
- Sub-agent can complete it fully without needing a cross-layer decision mid-task

**Do NOT spawn for:**
- 1–2 file edits — handle inline in the orchestrator (orchestration overhead exceeds benefit)
- Architecture or contract decisions — orchestrator decides first, then may delegate implementation
- Tasks requiring back-and-forth between layers — orchestrator stays in control
- Updating progress.md, config, or `.env.example` — orchestrator does these inline

---

### Task batching (critical for token efficiency)

**One sub-agent per layer per feature — not one per file.**

Bad (3x bootstrap cost):
```
spawn sub-agent → write schemas/auth.py
spawn sub-agent → write services/auth_service.py
spawn sub-agent → write routers/auth.py
```

Good (1x bootstrap cost):
```
spawn sub-agent → write schemas/auth.py + services/auth_service.py + routers/auth.py
```

Give each sub-agent all the files it needs to complete its layer's work in one shot.

---

### Orchestrator pre-spawn checklist (run before EVERY sub-agent spawn)

The orchestrator is the single source of truth. Sub-agents implement — they never design. Before spawning any sub-agent, the orchestrator must complete all of these steps:

```
PRE-SPAWN CHECKLIST
──────────────────────────────────────────────────────
[ ] 1. API contracts written in root progress.md → API Contracts table
        (every endpoint the BE will expose AND the FE will consume)
[ ] 2. BE sub-agent briefing prepared:
        — what the FE will call (exact request/response shapes)
        — what the BE must NOT change (locked contracts from prior tasks)
        — any FE-driven constraints (field names, error shapes FE depends on)
[ ] 3. FE sub-agent briefing prepared:
        — what the BE exposes (exact endpoint, auth, request/response shapes)
        — which store/hook owns each piece of data
        — any BE-driven constraints (field names, error shapes BE returns)
[ ] 4. Tests sub-agent briefing prepared (if applicable):
        — which modules to cover
        — mocking boundary (what is real, what is mocked)
        — coverage target
[ ] 5. Each sub-agent's task is fully self-contained (no mid-task cross-layer decision needed)
──────────────────────────────────────────────────────
```

**The key principle:** Root `progress.md → API Contracts` is the synchronisation bus between BE and FE. The orchestrator writes contracts there FIRST, then passes them verbatim to both agents. Neither agent may invent or change a contract without the orchestrator updating the table first.

---

### Context injection — what each sub-agent receives

Inject only what the sub-agent needs. Do not paste full files.

| Sub-agent | What to inject | Why |
|-----------|---------------|-----|
| Backend | `backend/progress.md → Current State + Resume Point` + **full API Contracts table from root** + **FE briefing** (what FE will call, field names FE depends on) | BE must know what it is building AND what the FE consumer expects |
| Frontend | `frontend/progress.md → Current State + Resume Point` + **full API Contracts table from root** + **BE briefing** (exact shapes BE returns, error format, auth header) | FE must consume exactly what BE built — no guessing |
| Tests | `tests/progress.md → Current State + Resume Point + Coverage Snapshot` + **both layers' file maps** (which files to test) | Tests agent needs to know what exists in both layers |
| Root/cross-cutting | `progress.md → Current State + Module Map` only | Cross-cutting tasks don't need layer internals |

Do not inject: full progress files, planning.md, source files, or node_modules paths.

---

### Rule scoping — what to include in each sub-agent prompt

Before building any sub-agent prompt, check `SPL/rules/rule-manifest.md`.
It is the authoritative table of which rules belong to which agent.

**The hard rule:** paste only the agent's own rules file (`[layer]-agents.md`).
Do NOT pre-paste on-demand rule files — the agent reads those itself when triggered.
Do NOT paste cross-layer rules (e.g., no Tailwind rules in a BE prompt, no backend architecture rules in a FE prompt).

Quick reference:
- BE prompt → `backend-agents.md` only. Never: tailwind, zustand, http-layer, react-pattern, http-layer-pattern.
- FE prompt → `frontend-agents.md` only. Never: backend-architecture, performance, rag, fastapi-pattern.
- Tests prompt → `tests-agents.md` only. Never: backend-architecture, tailwind, zustand, fastapi-pattern, react-pattern.

---

### Sub-agent prompt structure

```
## Sub-agent rules file
[paste full content of: SPL/templates/agent-system/[layer]-agents.md]
[DO NOT paste any on-demand rule files — agent loads them when triggered]

---

## Your task
[one paragraph: what to build, why it matters, what depends on it]

## Context (do not explore beyond this)
[paste: layer Current State — ~15 lines]
[paste: Resume Point — ~10 lines]

## API contracts (source of truth — do not deviate)
[paste: full root progress.md → API Contracts table]

## Cross-layer briefing
CONSUMER EXPECTATIONS (what the other layer depends on you for):
- [field name, type, shape the other layer will use]
- [error format the other layer handles]

DO NOT CHANGE without orchestrator approval:
- [locked contracts from prior tasks]

## Files to create/update
- [path] — [exact purpose]

## Done criteria
- [criterion]
- Verify before reporting: FE → tsc --noEmit | BE → ruff + mypy + pytest | Tests → pytest/vitest + coverage ≥ 80%

## Report format (respond with ONLY this — no narration, no code)
FILES_CHANGED: [path — what changed] | ...
FILES_CREATED: [path — purpose] | ...
DECISIONS: [decision — reason] or NONE
CONTRACT_CHANGES: [change — orchestrator must update root progress.md] or NONE
GAPS_FOUND: [gap at file:line] or NONE
VERIFIED: [tsc ✓ | ruff ✓ mypy ✓ | pytest N passed]
```

---

### Sub-agent report format (enforce strictly)

Sub-agents return ONLY the structured report block. No narration, no explanations, no code echoing.
Verbose sub-agent responses land in the orchestrator's context and bloat it. Keep reports under 8 lines.

```
FILES_CHANGED: backend/app/features/auth/router.py — added login + register endpoints
FILES_CREATED: backend/app/features/auth/service.py — JWT create/verify, password hash
DECISIONS: JWT stored server-side in session — avoids token leakage in logs
CONTRACT_CHANGES: NONE
GAPS_FOUND: No timeout on external OAuth call at service.py:47
VERIFIED: ruff ✓ mypy ✓
```

### Report validation gate (orchestrator must run before acting)

Before the orchestrator acts on any sub-agent report, validate the report format.

**Required fields** — all 6 must be present:
- `FILES_CHANGED`
- `FILES_CREATED`
- `DECISIONS`
- `CONTRACT_CHANGES`
- `GAPS_FOUND`
- `VERIFIED`

**If any field is missing or if `VERIFIED` is absent/empty:**
1. Do NOT act on the report.
2. Re-prompt the sub-agent: "Your report is missing: [field]. Resubmit with all 6 required fields."
3. Only proceed once a valid report is received.

A malformed report silently propagates wrong state. Reject it immediately.

### Post-milestone compliance check (orchestrator runs after every sub-agent)

After receiving a valid report and before proceeding to the next task:

```bash
# Validate progress.md integrity
python SPL/scripts/validate_progress.py <project_root>

# Check hard-blocker compliance for the layer that just ran
python SPL/scripts/check_compliance.py <project_root> --layer <fe|be>
```

**If either script exits non-zero:**
- The milestone is NOT done.
- Fix violations before spawning the next sub-agent or proceeding.
- Do not increment the milestone counter until both scripts pass.

This is the circuit breaker. A sub-agent that skips a step or drifts progress.md is caught here — not six tasks later.

---

### Delegation routing

| Task type | Sub-agent | Model |
|-----------|-----------|-------|
| New page, component, hook, FE API call | Frontend | **Sonnet 4.6** |
| New endpoint, service, schema, migration | Backend | **Sonnet 4.6** |
| Complex bug in FE or BE | FE or BE | **Sonnet 4.6** |
| Test additions, coverage, regression | Tests | **Sonnet 4.6** |
| Cross-cutting refactor | Root | **Sonnet 4.6** |
| Update progress.md / config / boilerplate | Any | Haiku 4.5 |
| Multi-area feature | Split per layer → spawn separately | Sonnet per layer |

---

### Cross-agent review (CRITICAL tasks only)

Tasks marked `Critical: Yes` in `planning.md` require an independent review pass after the implementing sub-agent reports done.

**When to trigger:** implementing sub-agent reports `VERIFIED: ✓` AND the task was marked `Critical: Yes`.

**How to spawn the review agent:**

```
CONTEXT:
[paste: task description from planning.md]
[paste: sub-agent report — FILES_CHANGED + FILES_CREATED]
[paste: root progress.md → API Contracts]

FILES_TO_REVIEW:
- [every path from FILES_CHANGED and FILES_CREATED]

BOUNDARY: read-only — do not modify any file.

REPORT FORMAT: use review-agents.md output format exactly.
```

Use `templates/agent-system/review-agents.md` as the review agent's rules.

**If `VERDICT: NEEDS_REWORK`:** send MUST_FIX items back to the implementing agent. Do not merge. Do not proceed to next task.
**If `VERDICT: APPROVED`:** proceed normally.

What counts as Critical: Yes:
- Authentication and authorization logic
- Any endpoint that calls an LLM provider
- Payment, billing, or data deletion flows
- Any feature that touches multiple layers simultaneously and has no rollback

---

### Orchestrator responsibilities

**Before spawning:**
- Write API contracts in root `progress.md → API Contracts` FIRST — sub-agents implement these, they do not invent them.
- Complete the pre-spawn checklist above for every sub-agent.
- Prepare cross-layer briefings: tell BE what FE will call, tell FE what BE will return.
- Batch all files for a layer into one sub-agent call — one agent per layer per feature.

**After sub-agents return:**
1. **Validate report format** — all 6 fields present? If not, re-prompt. Do not act on malformed reports.
2. **Run compliance scripts** — `validate_progress.py` + `check_compliance.py --layer <fe|be>`. Both must pass.
3. **Read `CONTRACT_CHANGES`** — if not NONE, update root `progress.md → API Contracts` immediately before the other layer's agent runs.
4. **Read `GAPS_FOUND`** — escalate to yourself (orchestrator), not to the sub-agent that reported it.
5. **Update root `progress.md → Current State`** to reflect what was built.
6. **For CRITICAL tasks:** spawn review agent before proceeding — do not skip.
7. **Increment `MILESTONES SINCE /compact`.** At 3 → update all progress files → output compact block → stop.

**Rules the orchestrator never breaks:**
- Never let a sub-agent design a contract — the orchestrator writes it first, the sub-agent implements it.
- Never spawn BE and FE agents in parallel for the same feature — BE runs first, its CONTRACT_CHANGES update root progress.md, then FE runs with the confirmed contract.
- Never let a sub-agent's verbose output stay in context — read the structured report, act on it, move on.
- Root `progress.md → API Contracts` is always updated before the consuming layer's agent is spawned.
