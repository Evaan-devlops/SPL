# App Template Guide

Use `templates/fullstack-ai-app/` as a baseline for new projects.

## Includes

- React + TypeScript + Vite + Tailwind frontend scaffold
- FastAPI backend scaffold with settings, logging, and API routes
- AI provider abstraction
- RAG and agent skeleton modules
- Docker Compose and Makefile for local development

## Typical customization steps

1. Rename app identifiers in env and README files.
2. Replace sample chat feature with your domain features.
3. Extend backend services and schemas.
4. Implement real AI provider and vector store adapters.
5. Add persistence/auth as required.

## Guardrails

- Keep env and settings centralized.
- Keep API contracts typed on both sides.
- Keep RAG and agent logic modular and testable.
