# Coding Standards

These rules apply to all layers. Enforce them during implementation and code review.

---

## General

- Smallest possible implementation first — no speculative features.
- No generic base classes unless there are at least two concrete implementations.
- No giant files — 400 lines typical max, 800 absolute max.
- No hidden magic — behavior must be traceable from call site.
- No duplicate parsing or validation logic — define once, reuse.
- No silent failures — every error must be logged or surfaced explicitly.
- No hardcoded values in logic — use constants, settings, or config.

---

## FastAPI / Python

- Type hints everywhere — parameters, return types, class fields.
- Pydantic at all system boundaries — request bodies, response models, settings.
- Thin route handlers — parse input, call service, return response. Nothing else.
- Service layer for business logic — services are reusable across routes and tasks.
- Async only when justified — use `async def` for I/O-bound work, not by default.
- Pure functions for transforms and parsers — no side effects, easy to test.
- Structured error handling — return consistent error shapes, log with context.
- Provider-specific code lives in `app/ai/providers/` — never inline SDK calls in routes.

---

## React / TypeScript / Tailwind

- Strict TypeScript — `strict: true` in `tsconfig.json`, no `any`.
- Small focused components — one concern per component.
- Reusable UI primitives only after a pattern appears in 3+ places.
- Business logic stays out of presentation components — use hooks or services.
- Central API client — all fetch/axios calls go through one typed module.
- Avoid unnecessary global state — prefer local state or server state (React Query, SWR).
- Loading, empty, and error states required for every async UI path.
- Tailwind only — no scattered inline styles or external CSS overrides.

---

## SQL / JSON / JSONL / WebSocket

- Explicit schemas — define column types, constraints, and validation rules.
- Version WebSocket message payloads when format may evolve.
- Validate all incoming and outgoing payloads at the boundary — fail fast.
- Isolate stream parsing logic — keep it in a dedicated module, independently testable.
- Test malformed and partial data cases — not just the happy path.
- Migrations are one-direction — never modify existing migration files.

---

## LLM / RAG / ReAct / Agent

- Strict tool contracts — every tool has an explicit typed input/output schema.
- Bounded loops — hard iteration cap on every agent run, no infinite loops.
- Retrieval must be observable — log retrieved chunks, scores, and source IDs.
- Fallback behavior defined — every agent path has an explicit failure/fallback response.
- Prompts and templates are versioned — stored as files, not inline strings.
- No silent failures — every tool call result (success or error) is logged.
- Provider-specific LLM code isolated behind an interface — orchestration never calls SDK directly.
