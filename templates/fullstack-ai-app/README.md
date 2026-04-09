# Fullstack AI App Template

Starter template for React + TypeScript + Vite + Tailwind frontend and FastAPI backend with AI-ready structure.

## Structure

- `frontend/`: web app
- `backend/`: API service
- `.env.example`: shared environment values
- `docker-compose.yml`: local multi-service startup
- `Makefile`: common commands

## Prerequisites

- Node.js 20+
- Python 3.11+
- `pip` and virtualenv support

## Quick start (local, no Docker)

1. Copy env files:
   - `cp .env.example .env` (or manually create)
   - `cp frontend/.env.example frontend/.env`
   - `cp backend/.env.example backend/.env`
2. Frontend:
   - `cd frontend`
   - `npm install`
   - `npm run dev`
3. Backend:
   - `cd backend`
   - `python -m venv .venv`
   - Activate venv
   - `pip install -r requirements.txt`
   - `uvicorn app.main:app --reload --port 8000`

Frontend runs on `http://localhost:5173`.
Backend runs on `http://localhost:8000`.

## Quick start (Docker Compose)

From template root:

- `docker compose up --build`

## Default API endpoints

- `GET /api/v1/health`
- `POST /api/v1/chat`

## Notes

- AI provider is abstracted in `backend/app/ai/providers/`.
- RAG skeleton lives in `backend/app/rag/`.
- Agent skeleton lives in `backend/app/agents/`.
