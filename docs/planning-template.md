# Planning — [Project Name]

> Generated from `idea.md`. Review this file. If something is wrong or incomplete, edit `idea.md` and say "process idea.md" again.
> When satisfied, say **"approved planning.md"** to generate `CLAUDE.md` and start coding.

---

## Application summary

| Field | Value |
|-------|-------|
| Name | |
| Purpose | |
| Frontend | React + TypeScript + Vite + Tailwind |
| Backend | FastAPI |
| Data layer | |
| AI / RAG / Agents | |
| Auth | |

---

## Architecture

```
your-app/
  frontend/                    React + TypeScript + Vite + Tailwind
    src/
      features/<feature>/      one folder per feature
      lib/http/                HTTP client + error mapping
      stores/                  ui.store.ts (toasts, UI state)
  backend/                     FastAPI
    app/
      features/<feature>/      router.py + service.py + schemas.py
      api/                     router.py (mounts all) + deps.py
      core/                    config.py + logging.py + errors.py
      db/                      session.py
  data/                        (if applicable)
```

Key backend features:
Key frontend pages:
External providers:

---

## Milestones

| # | Milestone | Covers |
|---|-----------|--------|
| M1 | | |
| M2 | | |

---

## Task list

### M1 — [Milestone name]

#### Task 1 — [Task name]
- **Objective:** What this delivers
- **Lane:** Backend / Frontend / Both / Data
- **Critical:** Yes / No — Yes triggers a cross-agent review after implementation
- **Files to create/update:**
  - `backend/app/features/x/router.py`
  - `backend/app/features/x/service.py`
  - `backend/app/features/x/schemas.py`
  - `frontend/src/features/x/api/xApi.ts`
  - `frontend/src/pages/X.tsx`
- **Dependencies:** None / Task N
- **Verification:** `pytest` / `npm run test` / manual step
- **Done criteria:** Specific conditions that must be true

#### Task 2 — [Task name]
- **Objective:**
- **Lane:**
- **Files to create/update:**
- **Dependencies:**
- **Verification:**
- **Done criteria:**

---

## Risks and mitigations

| Risk | Affected area | Mitigation |
|------|---------------|------------|
| | | |

---

## Verification matrix

| Task | Command | Expected result |
|------|---------|-----------------|
| | | |

---

## Open questions
_Things still unclear that need answering before or during implementation._

- [ ] Question 1
