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

### Minimal context injection

Inject only what the sub-agent needs. Do not paste full files.

| Sub-agent | Inject these sections only |
|-----------|---------------------------|
| Frontend | `frontend/progress.md → Frontend Current State` + `Resume Point` + `root progress.md → API Contracts` |
| Backend | `backend/progress.md → Backend Current State` + `Resume Point` + `root progress.md → API Contracts` |
| Tests | `tests/progress.md → Tests Current State` + `Resume Point` + `Coverage Snapshot` |
| Root | `progress.md → Current State` only |

Do not inject: full agents.md, full progress.md, planning.md, or any source file.

Sub-agent prompt structure:
```
MODEL: haiku  (or sonnet if complex)

CONTEXT (do not explore beyond this):
[paste: layer Current State — ~15 lines]
[paste: Resume Point — ~10 lines]
[paste: API Contracts if FE or BE — ~5 lines]

BOUNDARY: work only inside [folder]/

TASK:
[exact description — what to build]

FILES TO WRITE/EDIT:
- [path] — [what it should do]
- [path] — [what it should do]

DONE CRITERIA:
- [criterion]
- Verification must pass before reporting done (FE: tsc --noEmit | BE: ruff + mypy | Tests: pytest/vitest + coverage ≥ 80%)

REPORT FORMAT (respond with this exact structure, nothing else):
FILES_CHANGED: [path — one line] | [path — one line]
FILES_CREATED: [path — purpose]
DECISIONS: [decision — reason] or NONE
CONTRACT_CHANGES: [change] or NONE
GAPS_FOUND: [gap] or NONE
VERIFIED: [tsc ✓ | ruff ✓ mypy ✓ | pytest ✓ vitest ✓]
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

- Decide architecture and API contracts **before** delegating — sub-agents implement, they do not design.
- Batch all files for a layer into one sub-agent call.
- After sub-agents return: verify structured reports, update `root progress.md`, check contracts are consistent.
- For CRITICAL tasks: spawn review agent before merging — do not skip.
- Never let sub-agent reports accumulate in orchestrator context without processing — read, act, discard mentally.
- Update `MILESTONES SINCE /compact` counter. At 3 → update all progress files → suggest `/compact`.
