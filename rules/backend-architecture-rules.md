# Backend Architecture Rules

Applies to every FastAPI + Python backend built with SPL.
Full implementation reference: `docs/fastapi-pattern.md`.

---

## The separation model

```
app/
  main.py                        — app wiring only (5 things, nothing else)
  core/
    config.py                    — all env loading and settings
    logging.py                   — logging setup, once
    errors.py                    — global exception handlers
  api/
    router.py                    — mounts all feature routers
    deps.py                      — shared dependency injection (auth, db, providers)
  features/
    <feature>/
      router.py                  — thin route handlers for this feature
      schemas.py                 — Pydantic request/response models
      service.py                 — business logic, orchestration, integration
      models.py                  — internal domain dataclasses (not API models, optional)
      repository.py              — persistence queries for this feature (optional)
  db/
    session.py                   — database session factory
```

**Why feature-grouped, not layer-separated:**
All code for a feature lives in one folder. To understand or change `chat`, you look in `features/chat/` — not across `schemas/`, `services/`, `endpoints/` scattered at the top level.
Adding a feature = adding one folder. Sub-agents can own one feature folder cleanly.

**URL versioning lives in `main.py`, not in folders:**
```python
app.include_router(router, prefix="/api/v1")
```
No `v1/` subfolder needed. If you add `v2` later, mount a second router with a different prefix — not a second folder tree.

**Layer rules still apply inside each feature:**
- `router.py` calls `service.py` only — never touches `repository.py` directly.
- `service.py` calls `repository.py` and external providers — never calls another feature's `service.py` directly.
- `main.py` wires everything — never contains business logic.

---

## 1. main.py — wiring only

`main.py` does exactly five things and nothing else:

```python
# 1. Create FastAPI app
# 2. Configure logging
# 3. Configure middleware (CORS, etc.)
# 4. Mount routers
# 5. Expose health endpoint

app = FastAPI(title=settings.APP_NAME)

configure_logging()

app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, ...)

app.include_router(v1_router, prefix="/api/v1")

@app.get("/api/v1/health")
async def health() -> dict:
    return {"status": "ok"}
```

Rules:
- No business logic in `main.py`.
- No `os.getenv()` in `main.py` — all config via `settings`.
- No direct service calls in `main.py`.
- Startup/shutdown hooks go in `main.py` via `lifespan`, but they call setup functions — not inline logic.

---

## 2. Configuration — centralized in config.py

All environment loading lives in `app/core/config.py`. No exceptions.

```python
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # App
    APP_NAME: str = "MyApp"
    ENV: str = "development"
    DEBUG: bool = False

    # API
    API_PREFIX: str = "/api/v1"
    CORS_ORIGINS: str = "http://localhost:5173"

    # Database
    DATABASE_URL: str

    # External providers
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    # Feature flags
    ENABLE_STREAMING: bool = True

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]

    @property
    def is_production(self) -> bool:
        return self.ENV == "production"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
```

Rules:
- No `os.getenv()` anywhere outside `config.py`.
- No hardcoded URLs, keys, or timeouts in services or routes.
- CORS parsing logic lives in `config.py` as a property.
- Required settings fail at startup — not silently at runtime.
- All derived values (computed from env vars) are properties on `Settings`.

---

## 3. Logging — one line per module

`configure_logging()` called once in `main.py`. Every service uses `logger = logging.getLogger(__name__)` — never `print()`. Never log secrets or expose stack traces in API responses.

---

## 4. Routing — thin, feature-organized

```python
# app/api/router.py
from fastapi import APIRouter
from app.features.auth.router import router as auth_router
from app.features.chat.router import router as chat_router
from app.features.users.router import router as users_router

router = APIRouter()
router.include_router(auth_router,  prefix="/auth",  tags=["auth"])
router.include_router(chat_router,  prefix="/chat",  tags=["chat"])
router.include_router(users_router, prefix="/users", tags=["users"])
```

```python
# app/features/chat/router.py — thin handler
from fastapi import APIRouter, Depends
from app.features.chat.schemas import ChatRequest, ChatResponse
from app.features.chat.service import ChatService
from app.api.deps import get_chat_service

router = APIRouter()

@router.post("/", response_model=ChatResponse)
async def send_message(
    body: ChatRequest,
    service: ChatService = Depends(get_chat_service),
) -> ChatResponse:
    return await service.send(body)
```

Rules:
- One `router.py` per feature — not one giant `routes.py`.
- Route handlers do exactly: validate input → resolve deps → call service → return response model.
- No business logic in route handlers.
- URL prefix `/api/v1` set once in `main.py` — never hardcoded in feature routers.
- Use `response_model=` on all endpoints for automatic output validation.

---

## 5. Schemas — Pydantic at every boundary

```python
# app/features/chat/schemas.py
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    chat_id: str | None = None

class ChatResponse(BaseModel):
    chat_id: str
    response: str
    created_at: str

class ErrorResponse(BaseModel):
    detail: str
    request_id: str
```

Rules:
- All request bodies validated via Pydantic at the route boundary.
- All response shapes defined as Pydantic models — no raw dicts returned from routes.
- `response_model=` used on all endpoints.
- Validate service outputs when services return raw dicts or third-party payloads.
- Never trust unvalidated integration payloads — parse them through schemas.
- Use `Field(...)` for constraints: min/max length, regex, ge/le.
- Keep API schemas stable — frontend depends on these shapes.

---

## 6. Services — business logic and orchestration

```python
# app/features/chat/service.py
logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self, db: Session, provider: LLMProvider):
        self.db = db
        self.provider = provider

    async def send(self, request: ChatRequest) -> ChatResponse:
        # business logic here
        try:
            result = await self.provider.complete(request.message)
        except ProviderError as e:
            logger.error("Provider failure: %s", e, exc_info=True)
            raise HTTPException(status_code=502, detail={"message": "AI service unavailable.", "request_id": ...})

        return ChatResponse(chat_id=..., response=result.text, created_at=...)
```

Rules:
- All business logic, orchestration, and external calls in services.
- Services catch low-level errors and convert them to `HTTPException` or controlled shapes.
- Never let raw provider/SDK exceptions bubble up to routes.
- Use small private helper methods inside services to reduce duplication.
- Log detailed failure context inside service exception handlers.
- Services are testable in isolation — no direct `Request` objects in service signatures.

---

## 7. Dependency injection

```python
# app/api/deps.py
from fastapi import Depends
from app.core.config import settings
from app.db.session import get_db
from app.ai.providers.factory import get_provider
from app.features.chat.service import ChatService

def get_chat_service(
    db: Session = Depends(get_db),
) -> ChatService:
    provider = get_provider(settings.AI_PROVIDER)
    return ChatService(db=db, provider=provider)
```

Rules:
- Use `Depends(...)` for all service wiring — no hidden global state.
- All dependency functions live in `app/api/deps.py` — not inline in feature routers.
- Compose services through dependency functions when services need other services.
- Database sessions injected via `Depends(get_db)` — never created manually in routes.

---

## 8. Error handling

```python
# app/core/errors.py  ← lives in core/, registered in main.py
from fastapi import Request
from fastapi.responses import JSONResponse

async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled exception: %s", exc, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred.", "request_id": get_request_id(request)},
    )

# Register in main.py
app.add_exception_handler(Exception, global_exception_handler)
```

Standard error shape: `{"detail": string, "request_id": string}`

Rules:
- Catch integration/provider errors inside services, not in routes.
- Convert them to `HTTPException` with user-safe messages.
- All unhandled exceptions caught by global handler — no stack traces to clients.
- Log detailed failure server-side with `exc_info=True`.
- Never expose raw provider errors, SDK messages, or internal paths to clients.

---

## 9. Streaming (when app uses SSE or chat streaming)

Use explicit event models — not ad hoc chunk strings:

```python
# app/schemas/stream.py
from pydantic import BaseModel
from typing import Literal

class StreamStartEvent(BaseModel):
    type: Literal["start"]
    chat_id: str
    message_id: str

class StreamDeltaEvent(BaseModel):
    type: Literal["delta"]
    content: str

class StreamFinalEvent(BaseModel):
    type: Literal["final"]
    message_id: str
    total_tokens: int | None = None

class StreamErrorEvent(BaseModel):
    type: Literal["error"]
    message: str
```

```python
# app/features/chat/router.py
@router.post("/stream")
async def stream_message(
    body: ChatRequest,
    service: ChatService = Depends(get_chat_service),
) -> StreamingResponse:
    async def generate():
        try:
            async for event in service.stream(body):
                yield f"data: {event.model_dump_json()}\n\n"
        except Exception as e:
            logger.error("Stream failure: %s", e, exc_info=True)
            error = StreamErrorEvent(type="error", message="Stream failed. Please try again.")
            yield f"data: {error.model_dump_json()}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream", headers={
        "Cache-Control": "no-cache",
        "X-Accel-Buffering": "no",
    })
```

Rules:
- Use typed event models (`start`, `delta`, `final`, `error`) — not raw strings.
- Stream through `StreamingResponse` with `text/event-stream`.
- Stream failures produce a final `error` event — never a broken stream.
- Handle cancellation cleanly — catch `GeneratorExit` or `asyncio.CancelledError`.
- Keep stream serialization consistent — always `model_dump_json()`.

---

## 10. Persistence

Rules for file-based or lightweight persistence:
- Use file locking (`filelock`) when multiple processes may read/write the same file.
- Validate deserialized data through Pydantic models after loading.
- Write safely: write to a temp file, then atomically rename to the target path.
- Never write partial state to the live file.

```python
import tempfile, os, json

def write_safely(path: str, data: dict) -> None:
    dir_ = os.path.dirname(path)
    with tempfile.NamedTemporaryFile('w', dir=dir_, delete=False, suffix='.tmp') as f:
        json.dump(data, f)
        tmp_path = f.name
    os.replace(tmp_path, path)   # atomic on POSIX
```

Rules for database persistence:
- All DB access in repository/service layer — not in routes.
- Use SQLAlchemy sessions via `Depends(get_db)`.
- Migrations managed by Alembic — never manual schema changes in production.
- One migration per schema change — descriptive names.

---

## 11. Background tasks

```python
# app/features/refresh/service.py  (or wherever this feature lives)
class RefreshService:
    _running: bool = False

    async def run(self) -> None:
        if self._running:
            logger.info("Refresh already in progress — skipping")
            return
        self._running = True
        try:
            # do work
        except Exception as e:
            logger.error("Refresh failed: %s", e, exc_info=True)
        finally:
            self._running = False
```

Rules:
- Track in-progress state to prevent overlapping duplicate jobs.
- Log failures with full context.
- Expose job status to the API when useful (`GET /api/v1/jobs/refresh/status`).
- Use `asyncio.create_task()` or FastAPI `BackgroundTasks` — not blocking calls in routes.

---

## 12. Internal domain models

Use dataclasses or typed structures for internal objects that are not API schemas:

```python
# app/features/chat/models.py — internal model, not an API schema
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ChatSession:
    id: str
    user_id: str
    messages: list[dict]
    created_at: datetime
    updated_at: datetime
```

Rules:
- Keep internal models in `features/<feature>/models.py` — separate from `schemas.py` (API wire format).
- Internal models represent domain concepts — not HTTP shapes.
- Use `dataclasses` for simple internal structures; Pydantic only at API/persistence boundaries.
- Omit `models.py` entirely if the feature has no internal domain representation beyond the API schemas.

---

## Done criteria

- [ ] `main.py` contains only app setup — no business logic, no `os.getenv()`.
- [ ] All env vars loaded through `app/core/config.py` Settings — no scattered `os.getenv()`.
- [ ] Logging configured once in `app/core/logging.py` — module-level loggers in services.
- [ ] Endpoints are thin: validate → deps → service call → return response model.
- [ ] All routes have `response_model=` for output validation.
- [ ] Business logic in services, not in routes.
- [ ] Integration errors caught in services, converted to `HTTPException` with user-safe messages.
- [ ] No raw provider errors or stack traces in API responses.
- [ ] Streaming uses typed event models (`start`, `delta`, `final`, `error`).
- [ ] File writes use temp-file-then-rename pattern.
- [ ] Background tasks prevent duplicate runs and log failures.
- [ ] `tsc --noEmit` / `mypy` / `ruff` passes with no errors.
