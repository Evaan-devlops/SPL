# FastAPI Pattern

## Suggested structure

- `app/main.py`: app wiring, middleware, router mounting
- `app/core/`: settings, logging, shared config
- `app/api/`: route handlers
- `app/schemas/`: request/response models
- `app/services/`: business logic
- `app/ai/`: provider adapters
- `app/rag/`: retrieval pipeline
- `app/agents/`: orchestrator and tools

## Rules

- Keep route handlers thin
- Validate request/response schemas
- Centralize settings and CORS
- Log errors with context
- Include health endpoint
