.PHONY: help install dev test lint typecheck migrate upgrade downgrade docker-up docker-down logs clean

# ── Config ────────────────────────────────────────────────────────────────────
PYTHON     := python3
UVICORN    := uvicorn
APP        := app.main:app
ALEMBIC    := alembic

help:
	@echo ""
	@echo "  Production Resources API — available targets:"
	@echo ""
	@echo "  install        Install all dependencies (including dev)"
	@echo "  dev            Run dev server with hot-reload on :8000"
	@echo "  test           Run full test suite with coverage"
	@echo "  lint           Run ruff linter"
	@echo "  typecheck      Run mypy strict type check"
	@echo "  migrate        Generate new Alembic migration (use: make migrate msg='description')"
	@echo "  upgrade        Apply all pending migrations"
	@echo "  downgrade      Roll back last migration"
	@echo "  docker-up      Start DB + API via docker compose"
	@echo "  docker-down    Stop and remove containers"
	@echo "  logs           Tail API container logs"
	@echo "  clean          Remove __pycache__, .mypy_cache, .pytest_cache"
	@echo ""

# ── Local dev ─────────────────────────────────────────────────────────────────
install:
	pip install -e ".[dev]"

dev:
	$(UVICORN) $(APP) --reload --host 0.0.0.0 --port 8000

# ── Quality ───────────────────────────────────────────────────────────────────
test:
	pytest tests/ -v --tb=short

lint:
	ruff check app/ tests/

typecheck:
	mypy app/ --ignore-missing-imports

# ── Alembic ───────────────────────────────────────────────────────────────────
migrate:
	$(ALEMBIC) revision --autogenerate -m "$(msg)"

upgrade:
	$(ALEMBIC) upgrade head

downgrade:
	$(ALEMBIC) downgrade -1

# ── Docker ────────────────────────────────────────────────────────────────────
docker-up:
	docker compose up --build -d
	@echo "Waiting for DB to be healthy..."
	@sleep 3
	docker compose exec api alembic upgrade head
	@echo "API is up at http://localhost:8000"
	@echo "Docs at  http://localhost:8000/docs"

docker-down:
	docker compose down -v

logs:
	docker compose logs -f api

# ── Cleanup ───────────────────────────────────────────────────────────────────
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "Clean complete."
