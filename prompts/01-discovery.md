# Discovery Prompt

Before any implementation, produce a discovery summary. This replaces assumptions with explicit decisions.

---

## 1. Feature goal

- What is the exact goal of this feature in one sentence?
- What problem does it solve for the user?

## 2. Inputs and outputs

- What are the exact inputs? (user action, API request, file, event, message)
- What are the exact outputs? (UI change, API response, persisted data, emitted event)
- Define the shape of each input and output explicitly.

## 3. Pages and UI flows

- List all pages / views involved.
- Define key user actions per page.
- Define all UI states required:
  - loading state
  - empty state
  - error state
  - success / populated state

## 4. API contracts

- List endpoints with method + path.
- Define request schema (fields, types, required vs optional).
- Define response schema (fields, types).
- Define error response format (`error.code`, `error.message`, optional `error.details`).

## 5. WebSocket / streaming (if applicable)

- Define the message format for each event type (client → server and server → client).
- Define the message schema (fields, types, version if needed).
- Define partial/incomplete message handling behavior.
- Define connection lifecycle: connect, reconnect, disconnect, error.

## 6. Data models

- List backend models and frontend types.
- Identify required vs optional fields.
- Map persistence needs (DB, file, in-memory, vector store).

## 7. Auth needs

- State whether auth is required.
- Define auth mode (none, API key, JWT, OAuth, etc.).
- Identify protected routes and role needs.

## 8. AI provider needs

- List provider(s) required (OpenAI, Anthropic, local).
- Define model IDs and fallback strategy.
- Identify rate-limit and timeout constraints.

## 9. LLM / RAG / agent boundaries

- Define what the LLM is responsible for and what it is not.
- If RAG is involved: define retrieval inputs, chunk source, and citation requirements.
- If an agent is involved: define the tool list, tool schemas, iteration limit, and failure behavior.
- Define where LLM output is trusted vs validated.

## 10. Error cases

- List all expected failure modes per layer (FE, BE, external provider, data).
- Define the behavior for each failure: retry, fallback, surface error to user, log silently.

## 11. Env variables

- Enumerate all required env vars by layer:
  - root
  - frontend (`VITE_` prefix)
  - backend (`AI_` prefix for AI vars where practical)
- Mark secrets clearly.

## 12. Config files

- Identify config files to create or update.
- Include runtime and tooling config (lint, build, docker, deployment).

## 13. Deployment assumptions

- Define local dev assumptions (ports, hostnames, CORS origins).
- Define container / cloud assumptions if relevant.

---

## Output format

- **Assumptions** — what is assumed without explicit confirmation
- **Open questions** — what must be answered before coding starts
- **Proposed architecture** — which lanes are active (FE / BE / DATA) and how they connect
- **Initial file plan** — exact files to create or modify, grouped by lane
