# React Pattern

## Suggested structure

- `src/app/`: app shell and routing
- `src/features/`: feature modules
- `src/components/`: shared UI
- `src/hooks/`: reusable hooks
- `src/services/`: API client/services
- `src/lib/`: env and utility wrappers
- `src/types/`: shared types
- `src/styles/`: global styles and tokens

## Rules

- Type API responses and feature state
- Keep feature logic in feature folders
- Use shared API and env wrappers
- Implement loading/empty/error states for async screens
