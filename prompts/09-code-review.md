# Code Review Prompt

Run this review after implementation, before marking work done.

The goal is to catch overengineering, duplication, abstraction debt, and missing failure handling — not just correctness.

---

## Review checklist

### 1. Smallest solution?
- Is this the minimal implementation that satisfies the requirement?
- Could any file, class, hook, or service be removed without breaking behavior?
- Are there speculative features added beyond what was asked?

### 2. Unnecessary structure?
- Any file created that is not clearly needed?
- Any class or base class introduced without more than one concrete use?
- Any hook, service, or utility that exists for a single call site?

### 3. Duplicate logic?
- Are the same transforms, validations, or parsers written more than once?
- Does the frontend duplicate logic already enforced by the backend schema?
- Are there repeated class strings, conditions, or fetch patterns that should be extracted?

### 4. Avoidable abstraction?
- Is any abstraction layer used only once?
- Would the code be simpler and equally correct as a direct call?
- Are interfaces or adapters added before there is more than one implementation?

### 5. Typing gaps?
- Are all function parameters and return types explicit?
- Are API response types defined and consumed (not typed as `any` or untyped)?
- Are Pydantic schemas used at all backend boundaries?
- Are TypeScript types defined for all API contracts and shared state?

### 6. Failure handling?
- Are all async paths covered with error states?
- Do all route handlers return structured errors on failure?
- Are WebSocket and streaming paths protected against partial/malformed data?
- Are external calls (AI provider, DB, vector store) guarded with explicit failure handling?
- Is any error silently swallowed?

### 7. Code size?
- Any file over 400 lines? Flag it.
- Any function over 50 lines? Flag it.
- Any nesting deeper than 4 levels? Flag it.

### 8. No hardcoded values?
- No secrets, base URLs, model IDs, or magic numbers in logic files.
- All config resolved through settings module (backend) or env wrapper (frontend).

---

## Output format

For each flag:
- **File + line** where the issue appears
- **Category** (overengineering / duplication / abstraction / typing / failure handling / size / config)
- **Fix** — specific change needed or "justify or remove"

Severity levels:
- **MUST FIX** — blocks done criteria
- **SHOULD FIX** — fix now if low effort
- **NOTE** — acknowledge, fix later
