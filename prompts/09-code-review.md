# Code Review Prompt

Run this after implementation, before reporting done. Work through every applicable section.
Flag every issue with `file:line — category — fix`. No issue without a location.

Severity:
- **MUST FIX** — blocks done. Fix before reporting.
- **SHOULD FIX** — fix now if low effort. Report in GAPS_FOUND if deferred.
- **NOTE** — log and move on.

---

## 1. Clean, minimal code (MUST FIX if violated)

Remove waste. Do not over-optimize. Readable and explicit beats terse and clever.

**Remove:**
- [ ] Files, functions, classes, hooks, or services with only one caller and no clear reuse case.
- [ ] Unused function parameters, imports, and variables.
- [ ] Commented-out code blocks.
- [ ] `console.log`, `print`, or debug statements.
- [ ] TODO/FIXME that should have been resolved during this task.
- [ ] Wrapper functions that do nothing but call one other function — inline them.
- [ ] Abstractions, interfaces, or base classes with only one implementation — flatten them.
- [ ] Speculative features added beyond what the task required.

**Do NOT remove or shorten:**
- [ ] Error handling and validation — never cut these to reduce line count.
- [ ] Meaningful variable names — no single-letter vars outside loop counters.
- [ ] Readability — a clear 10-line function beats a clever 3-liner that needs a comment to explain it.
- [ ] Necessary comments that explain *why* (not *what*) for non-obvious logic.

---

## 2. Code size (MUST FIX if over limit)

- [ ] Any file over 400 lines? Split by responsibility.
- [ ] Any function over 40 lines? Extract sub-functions.
- [ ] Any nesting deeper than 4 levels? Flatten with early returns or extracted helpers.

---

## 3. Duplication (MUST FIX if duplicated)

- [ ] Same logic written more than once across files? Extract to shared util.
- [ ] Frontend duplicating validation already enforced by backend schema? Remove frontend copy.
- [ ] Same Tailwind class pattern repeated 2+ times? Extract to `cn()` variant or component.
- [ ] Same error message string in multiple places? Centralise in `errors.ts`.

---

## 4. Typing (MUST FIX if untyped)

**Both layers:**
- [ ] Every function has explicit parameter types and return type.
- [ ] No `any`. No untyped `unknown` passed through without a type guard.
- [ ] All API request/response shapes are typed — not inferred from raw fetch/response.

**Backend:**
- [ ] All routes have `response_model=`. No raw dicts returned.
- [ ] All request bodies are Pydantic schemas.
- [ ] Services return typed models, not dicts.

**Frontend:**
- [ ] All API call functions are typed (`ApiResult<T>`).
- [ ] All Zustand store state is typed with explicit interface.
- [ ] Component props are typed — no implicit `any` from missing prop types.

---

## 5. Architecture compliance (MUST FIX if violated)

**Backend hard rules:**
- [ ] No `os.getenv()` outside `app/core/config.py`.
- [ ] Route handlers are thin: validate → resolve deps → call service → return. No business logic.
- [ ] Business logic is in `service.py` — not in `router.py` or `repository.py`.
- [ ] DB queries are in `repository.py` — services do not query DB directly.
- [ ] Provider errors (LLM, DB, HTTP) are caught in services and converted to `HTTPException` with user-safe messages. No raw SDK exceptions reach routes.
- [ ] No stack traces or internal detail in API error responses.
- [ ] Streaming uses typed event models (`start`, `delta`, `final`, `error`) — not ad hoc strings.

**Frontend hard rules:**
- [ ] No `fetch()` outside `src/lib/http/client.ts`.
- [ ] No `import.meta.env` outside `src/lib/env.ts`.
- [ ] No JSON parsing or shape validation in Zustand stores or hooks — only in `api/schemas.ts`.
- [ ] Domain state in `<feature>.store.ts`, UI state in `ui.store.ts` — not mixed.
- [ ] Components use narrow selectors — no whole-store subscriptions.
- [ ] Every component handles loading, error, and empty states.

---

## 6. Failure handling (MUST FIX if missing)

- [ ] Every `async` function has explicit error handling — nothing silently swallowed.
  "Silently swallowed" = an empty `except`/`catch` block, or one that only assigns to a variable with no logging, re-raise, or error return. Every `except`/`catch` must do at least one of: log the error, return an error result, or re-raise.
  ```python
  # WRONG — silent swallow
  try: result = call()
  except Exception: pass

  # WRONG — assigned but never used or returned
  try: result = call()
  except Exception as e: error = e

  # CORRECT
  try: result = call()
  except SomeError as exc:
      logger.error("call failed: %s", exc, exc_info=True)
      raise HTTPException(502, "Service unavailable.") from exc
  ```
- [ ] All external calls (LLM, DB, HTTP) have timeout config and failure handling.
- [ ] WebSocket and streaming paths handle partial, malformed, and aborted data.
- [ ] Frontend: every API call result is checked (`if (!result.ok)`) before accessing `.data`.
- [ ] No unhandled promise rejections — every `Promise` chain has `.catch()` or `await` inside `try/catch`.

---

## 7. Security (MUST FIX if violated)

- [ ] No secrets, API keys, or tokens hardcoded anywhere — all from config/env.
- [ ] No user input concatenated directly into system prompts — sanitized first.
- [ ] No sensitive data (keys, tokens, passwords) in logs or error responses.
- [ ] All LLM-calling endpoints require authentication.
- [ ] User input `max_length` enforced in Pydantic schema before reaching service.
- [ ] LLM output sanitized before frontend HTML rendering.

---

## 8. Performance (SHOULD FIX)

- [ ] No DB queries inside loops — use `selectinload`/`joinedload` for relationships.
- [ ] No LLM calls inside loops — batch where provider supports it.
- [ ] `max_tokens` set explicitly on every LLM call.
- [ ] No re-embedding content that already has embeddings.
- [ ] Frontend: user-input-triggered API calls are debounced (≥300ms).
- [ ] No polling where a single fetch or websocket would suffice.

---

## 9. Config and docs (SHOULD FIX)

- [ ] `.env.example` updated for any new env vars.
- [ ] README updated if setup or run behavior changed.
- [ ] No magic numbers in logic — named constants or config values.

---

## Output format

List every flagged item as:

```
MUST FIX   file:line — category — specific fix required
SHOULD FIX file:line — category — specific fix required
NOTE       file:line — category — observation
```

If nothing to flag in a section, write `✓` next to the section heading and move on.
No issue without a file:line reference. No vague flags like "consider refactoring".
