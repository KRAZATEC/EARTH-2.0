PY=uv run --directory services --frozen
.PHONY: setup db migrate seed dev test refresh-usgs build serve browser
setup:
	uv sync --directory services --frozen --python 3.13
	npm ci --prefix apps/web
	@docker --version || echo "Docker is optional for SQLite"
	@test -f .env || echo "Using default local SQLite settings"
db:
	docker compose -f infra/compose.yaml up -d --wait db storage
migrate:
	$(PY) alembic upgrade head
seed:
	$(PY) python -m earth.ingest seed
dev:
	$(PY) python ../scripts/dev.py
test:
	npm test --prefix apps/web
	$(PY) pytest -q
	$(MAKE) browser
refresh-usgs:
	$(PY) python -m earth.ingest refresh
build:
	npm run build --prefix apps/web
serve:
	$(PY) python -m uvicorn earth.api:app --host 127.0.0.1 --port 8210
browser: build
	$(PY) python ../tests/browser.py --standalone
