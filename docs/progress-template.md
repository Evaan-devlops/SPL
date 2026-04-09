# Progress — [Application Name]

> This file lives in the **application you are building** — not in superpowers-lite or faststack-mcp.
> It tracks the entire development of that application from start to finish.
> Update it after each meaningful coding step. Keep entries concise and auditable.

---

## Application Overview

Fill this in once at the start of the project. Update if the scope changes.

| Field | Value |
|-------|-------|
| Application name | |
| Purpose | What this app does in one sentence |
| Frontend | React + TypeScript + Vite + Tailwind |
| Backend | FastAPI |
| Data layer | Yes / No — (describe if yes: PostgreSQL, SQLite, JSONL, vector store, etc.) |
| AI / RAG / Agents | Yes / No — (describe if yes) |
| Key backend modules | e.g. auth, chat, ingestion, agent |
| Key frontend pages | e.g. Home, Dashboard, Chat, Settings |
| External providers | e.g. OpenAI, Anthropic, Pinecone |
| Auth | None / API key / JWT / OAuth |

---

## Architecture snapshot

Brief description of how the app is structured. Update this as the architecture stabilises.

```
frontend/          React + TypeScript + Vite + Tailwind
  src/
    pages/         Top-level pages
    components/    Shared UI components
    features/      Feature-specific modules
    api/           Typed API client
    hooks/         Custom hooks
    lib/           Utilities and env wrapper

backend/           FastAPI
  app/
    routers/       Route handlers
    services/      Business logic
    schemas/       Pydantic models
    ai/providers/  LLM / RAG provider adapters
    core/          Settings, logging, startup
```

---

## Development log

Add a new entry below for each feature, task, or session.
Most recent entry goes at the top.

---

### [Feature or Task Name] — [YYYY-MM-DD]

#### Current task
One-sentence description of what is being implemented.

---

#### Backend

| Change | Concept / Pattern | Location | Reason |
|--------|-------------------|----------|--------|
| Added X endpoint | Route + service split | `backend/app/routers/x.py`, `backend/app/services/x_service.py` | Expose Y to frontend |
| Added Pydantic schema for Z | Schema validation | `backend/app/schemas/z.py` | Validate incoming request body |

#### Frontend

| Change | Concept / Pattern | Location | Reason |
|--------|-------------------|----------|--------|
| Added X page | Page component + React Query | `frontend/src/pages/X.tsx`, `frontend/src/hooks/useX.ts` | Display Y to user |
| Added typed API call | Central API client | `frontend/src/api/xApi.ts` | Consume new backend endpoint |

#### Data _(only if this feature uses a data layer)_

| Change | Concept / Pattern | Location | Reason |
|--------|-------------------|----------|--------|
| Added migration for X table | Alembic migration | `backend/alembic/versions/xxxx_add_x.py` | Persist Y |

---

#### Extra features added beyond request
_List anything implemented that was not explicitly requested. If none, write "None."_

- [feature] — [brief reason it was added]

---

#### Vulnerable / risky areas

| Location | Risk | Why it matters | Recommended mitigation |
|----------|------|----------------|------------------------|
| `backend/app/services/x_service.py:42` | No timeout on external API call | Hangs indefinitely if provider is slow | Add `httpx` timeout config |
| `frontend/src/hooks/useX.ts` | Error state not handled | User sees blank screen on failure | Add error boundary or fallback UI |

_If no risks identified, write "None identified."_

---

#### Pending / known gaps
_Things that are incomplete, deferred, or need a follow-up._

- [ ] Item 1
- [ ] Item 2

---

<!-- Add the next feature/task/session entry above this line -->
