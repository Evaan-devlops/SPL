# Coding Standards

## Clean code (enforced — not a preference)

Write the simplest code that is correct, readable, and does exactly what is required.
Do not over-optimize. Readable beats clever. Explicit beats terse.

- Write only what the task requires. No extra endpoints, params, flags, or config knobs.
- No wrapper function that does nothing but call one other function — inline it.
- No abstraction, interface, or base class with only one implementation — flatten it.
- No helper extracted for a single call site — three similar lines beats a premature util.
- No commented-out code. No debug `print`/`console.log`. No unused imports or variables.
- Do not micro-optimize (bit tricks, obscure one-liners, manual loop unrolling) — write clear code and let the runtime optimize.
- Do not remove necessary error handling or validation to reduce line count.

## Always
- Max 800 lines per file — extract when approaching the limit.
- Functions under 40 lines — extract named helpers rather than growing the function.
- No speculative features — implement only what the current task requires.
- No comments that restate what the code does — name so the code reads itself.
- `async def` for I/O-bound work only — not by default on every function.

## Backend-specific (all stacks)
- Provider/integration code isolated in its own module — never inline in routes or services.
- Migrations are one-direction — never modify an existing migration file, only add new ones.
- WebSocket message payloads are discriminated unions with an explicit `type` field — versioned when format may evolve.
- Stream/binary parsing logic in a dedicated module — not inline in route handlers.
- No `process.exit()` or `os._exit()` in workers — use AbortSignal/graceful shutdown.

## FastAPI/Python-specific
- `app/ai/providers/` for LLM adapters — never imported directly in routes or services.
- `requirements.txt` pinned — no floating `>=` ranges in production deps unless intentional.

## Fastify/Bun/TypeScript-specific
- `src/config/config.ts` is the only file allowed to read `process.env`.
- `buildServer()` is a factory function — Fastify instance must never be a module-level export.
- All Zod schemas in `src/api/schemas/` — never inline schema definitions in handler files.
- postgres.js tagged templates only — no raw SQL string building.
- pino structured logging — no `console.*` calls in source files.

## LLM / RAG / Agent
- Every tool has an explicit typed input/output schema.
- Hard iteration cap on every agent run — no unbounded loops.
- Log retrieved chunks, scores, and source IDs — retrieval must be observable.
- Every agent path has an explicit failure/fallback response defined.
- Prompts stored as versioned files — not inline strings in code.
- Provider-specific LLM code isolated behind an interface — orchestration never calls the SDK directly.
