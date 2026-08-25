.PHONY: install dev-api dev-web test check build

install:
	cd backend && uv sync --extra dev
	cd frontend && npm install

dev-api:
	cd backend && uv run uvicorn open_cloud_deck.main:app --reload --port 8000

dev-web:
	cd frontend && npm run dev

test:
	cd backend && uv run pytest

check:
	cd backend && uv run ruff check .
	cd frontend && npm run typecheck

build:
	cd frontend && npm run build

