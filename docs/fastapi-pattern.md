# FastAPI Pattern

## Folder structure

```
app/
  main.py                         # app wiring, middleware, router mount, health endpoint
  core/
    config.py                     # all settings — only place for os.getenv()
    logging.py                    # structured logging setup
    errors.py                     # global exception handlers
  api/
    router.py                     # include all feature routers here
    deps.py                       # shared FastAPI dependencies (get_db, get_current_user)
  features/
    <feature>/
      router.py                   # route handlers — thin: validate → resolve deps → call service → return
      service.py                  # business logic
      schemas.py                  # Pydantic request/response models
      models.py                   # SQLAlchemy ORM models (if DB-backed)
      repository.py               # DB queries — never in services directly
  db/
    session.py                    # async engine, SessionLocal, get_db
  ai/                             # provider adapters (LLM, embeddings) — isolated from features
  rag/                            # retrieval pipeline — isolated from features
  agents/                         # orchestrator and tools — isolated from features
```

## Rules

- URL versioning set in `main.py`: `app.include_router(api_router, prefix="/api/v1")` — never in folder names.
- Route handlers do only: validate → resolve deps → call service → return response model. No business logic.
- All routes have `response_model=` — no raw dicts returned from routes.
- All request/response shapes are Pydantic schemas in `features/<feature>/schemas.py`.
- Business logic in `service.py`, DB queries in `repository.py` — services never query DB directly.
- Provider errors (LLM, HTTP, DB) caught in services, converted to `HTTPException` with user-safe messages.
- No `os.getenv()` outside `core/config.py`.
- Streaming uses typed event models (`start`, `delta`, `final`, `error`) — never ad hoc strings.
- **No passlib** — use `bcrypt` directly (see password hashing pattern below).

## Password hashing pattern

```python
# requirements.txt — use bcrypt directly, never passlib
# bcrypt>=3.2.0

# app/features/auth/service.py
import bcrypt

def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def _verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
```

```python
# app/features/auth/schemas.py — always enforce strength at the schema boundary
import re
from pydantic import BaseModel, Field, field_validator

class RegisterRequest(BaseModel):
    password: str = Field(..., min_length=8, max_length=72)  # 72 = bcrypt byte hard limit

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password must be 72 characters or fewer.")
        if not re.search(r"[A-Za-z]", v):
            raise ValueError("Password must contain at least one letter.")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit.")
        if not re.search(r"[@$!%*#?&^_\-]", v):
            raise ValueError("Password must contain at least one special character (@$!%*#?&^_-).")
        return v
```

**Why not passlib:** `passlib` is unmaintained and incompatible with `bcrypt>=4.0`. It raises `ValueError: password cannot be longer than 72 bytes` even for short passwords when `bcrypt>=4.0` is installed. Direct `bcrypt` calls work with any version.

---

## AppError — domain exception class

Define `AppError` in `app/core/errors.py`. Services raise it; the `app_error_handler` converts it to a typed JSON response.

```python
# app/core/errors.py
class AppError(Exception):
    """Raise from any service to return a structured HTTP error response.

    Usage:
        raise AppError(404, "Chat not found.")
        raise AppError(409, "Email already registered.")
        raise AppError(403, "You do not have access to this resource.")
    """
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)
```

Rules:
- Use `AppError` for expected domain failures (not found, conflict, forbidden).
- Use `HTTPException` only inside route handlers — never in services.
- Use unhandled exceptions (re-raise) for truly unexpected failures — the global handler catches them.

---

## Error handlers — full set (all three required in every project)

```python
# app/core/errors.py
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Flatten Pydantic 422 errors into one readable string instead of a nested array."""
    messages = []
    for error in exc.errors():
        loc = " → ".join(str(p) for p in error["loc"] if p != "body")
        msg = error["msg"]
        messages.append(f"{loc}: {msg}" if loc else msg)
    return JSONResponse(status_code=422, content={"detail": " | ".join(messages)})

async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled exception on %s %s: %s", request.method, request.url.path, exc, exc_info=True)
    from app.core.config import settings
    detail = f"{type(exc).__name__}: {exc}" if settings.DEBUG else "An unexpected error occurred."
    return JSONResponse(status_code=500, content={"detail": detail})
```

```python
# main.py — register all three, order matters (most specific first)
from fastapi.exceptions import RequestValidationError
from app.core.errors import validation_error_handler, app_error_handler, global_exception_handler

app.add_exception_handler(RequestValidationError, validation_error_handler)
app.add_exception_handler(AppError, app_error_handler)
app.add_exception_handler(Exception, global_exception_handler)
```

```ini
# .env (development)
ENV=development
DEBUG=True
```

Result for bad input: `{"detail": "email: value is not a valid email address: An email address must have an @-sign."}`
Result for server crash (dev): `{"detail": "ValueError: ..."}`
Result for server crash (prod): `{"detail": "An unexpected error occurred."}`

---

## Minimal route example

```python
# app/features/chat/router.py
from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.features.chat.schemas import ChatRequest, ChatResponse
from app.features.chat.service import ChatService

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/", response_model=ChatResponse)
async def send_message(
    body: ChatRequest,
    user=Depends(get_current_user),
    service: ChatService = Depends(),
):
    return await service.send(user_id=user.id, message=body.message)
```

```python
# app/api/router.py
from fastapi import APIRouter
from app.features.chat.router import router as chat_router

api_router = APIRouter()
api_router.include_router(chat_router)
```

```python
# app/main.py
from fastapi import FastAPI
from app.api.router import api_router

app = FastAPI()
app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
async def health():
    return {"status": "ok"}
```
