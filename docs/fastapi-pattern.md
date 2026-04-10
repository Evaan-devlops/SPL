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
