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

## Superpowers-lite rules (always active)

Read and follow all of these before any action:

- superpowers-lite/prompts/00-system.md
- superpowers-lite/rules/coding-standards.md
- superpowers-lite/rules/backend-rules.md
- superpowers-lite/rules/ui-rules.md
- superpowers-lite/rules/api-contracts.md
- superpowers-lite/rules/env-rules.md
- superpowers-lite/rules/naming.md
- superpowers-lite/rules/done-criteria.md

## Project facts

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`
- API prefix: `/api/v1`
- Backend env: `backend/.env`
- Frontend env: `frontend/.env`
- Key backend modules: [from planning.md]
- Key frontend pages: [from planning.md]

## Input and tracking

- `idea.md` — write all new ideas, changes, bugs, rules here. Say "process idea.md" to act.
- `planning.md` — current task plan. Updated by Claude when idea.md is processed.
- `progress.md` — full development log. Maintained by Claude during implementation.
```

2. Initialize `progress.md` at the project root using `docs/progress-template.md`.
   Fill in Application Overview and Architecture snapshot from `planning.md`.

3. Confirm to the user:
```
CLAUDE.md created.
progress.md initialized.
Ready to start coding. Beginning Task 1.
```

4. Begin implementation — Task 1 from `planning.md` — using `prompts/03-implementation.md` and `prompts/05-tdd.md`.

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
