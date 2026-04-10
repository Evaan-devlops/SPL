# Security Rules

Applies to every AI app built with SPL. Load this file when: adding auth, handling user input that reaches an LLM, adding a new endpoint, or deploying.

---

## 1. Authentication and authorization

- Every endpoint that triggers an LLM call, reads user data, or writes anything must require authentication.
- No unauthenticated endpoints that call external providers — each call costs money and is trivially abused.
- Authorization checked in the service layer, not just at the route — a valid token does not mean access to any resource.
- Never derive permissions from data returned by the client. Verify server-side on every request.

---

## 2. Prompt injection

User input that reaches an LLM system prompt is an injection surface. Treat it like SQL injection.

- Never concatenate raw user input directly into a system prompt.
- Separate system instructions from user content structurally — use the `system` / `user` / `assistant` roles correctly.
- Validate and sanitize user input before including it in any prompt: strip control characters, enforce max length.
- If the app uses tools/function-calling: validate tool arguments returned by the LLM before executing them — never trust LLM output as safe input to a function.
- Log the sanitized prompt (not raw user input) for debugging — never log raw user messages that may contain PII.

---

## 3. API key and secret protection

- No API keys, secrets, or credentials anywhere in source code, comments, or log output.
- All keys loaded from environment via `app/core/config.py` (backend) or `.env` file (never committed).
- Never log `settings.OPENAI_API_KEY` or any provider key — even partially.
- Exception handlers must not include raw provider error messages — they often contain key fragments or account info.
- `.env` files in `.gitignore`. `.env.example` contains only placeholder values.

---

## 4. Rate limiting on LLM endpoints

- Every endpoint that calls an LLM provider must have rate limiting — no exceptions.
- Rate limit per user/IP, not just globally.
- Return `429 Too Many Requests` with a `Retry-After` header — not a 500.
- LLM calls are expensive and slow — an unprotected endpoint is a DoS and cost vector.

Minimal implementation:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/chat")
@limiter.limit("10/minute")
async def chat(request: Request, body: ChatRequest, ...):
    ...
```

---

## 5. Input validation before LLM calls

- Enforce `max_length` on all user input fields that feed into prompts — at the Pydantic schema level.
- Reject requests that exceed your chosen context budget before calling the provider.
- Never let a user control `max_tokens`, `temperature`, `model`, or any provider parameter directly.
- All provider parameters come from `settings` — never from request body.

```python
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    # No model, no temperature, no system_prompt from user
```

---

## 6. LLM output handling

- Never render raw LLM output as HTML — sanitize before display to prevent XSS.
- If LLM output is used to construct a file path, SQL query, shell command, or URL — treat it as untrusted input and validate/escape it.
- LLM output containing tool call arguments must be validated against the tool's input schema before execution.

---

## 7. Logging safety

- Never log: raw request bodies, user messages, LLM prompts, API keys, passwords, tokens, or PII.
- Log request IDs and operation names — enough to trace a failure without capturing sensitive content.
- Backend error responses to clients must never include stack traces, internal paths, or provider SDK messages.

---

## Done criteria

- [ ] All LLM-calling endpoints require authentication
- [ ] Rate limiting applied to all LLM endpoints
- [ ] User input max_length enforced in Pydantic schema before reaching LLM
- [ ] No raw user input concatenated into system prompts
- [ ] LLM tool call arguments validated before execution
- [ ] No API keys or secrets in source, logs, or error responses
- [ ] LLM output sanitized before HTML rendering
- [ ] `.env` in `.gitignore`, `.env.example` has only placeholders
