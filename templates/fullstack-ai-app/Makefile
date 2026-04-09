SHELL := /bin/sh

.PHONY: frontend-install frontend-dev backend-install backend-dev dev

frontend-install:
	cd frontend && npm install

frontend-dev:
	cd frontend && npm run dev

backend-install:
	cd backend && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

backend-dev:
	cd backend && uvicorn app.main:app --reload --port 8000

dev:
	docker compose up --build
