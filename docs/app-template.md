# App Template Guide

Use `templates/fullstack-ai-app/` as a baseline for new projects.

## Includes

- React + TypeScript + Vite + Tailwind frontend scaffold
- FastAPI backend scaffold with settings, logging, and API routes
- AI provider abstraction
- RAG and agent skeleton modules
- Docker Compose and Makefile for local development

## Setup steps

1. Copy `SPL/templates/CLAUDE.md` to your project root.
2. Fill in the placeholders: project name, database, AI provider, SPL path.
3. Rename app identifiers in env and README files.
4. Replace sample chat feature with your domain features.
5. Write your idea in `idea.md`, then say `process idea.md` to begin.

## Guardrails

- Keep env and settings centralized.
- Keep API contracts typed on both sides.
- Keep RAG and agent logic modular and testable.
