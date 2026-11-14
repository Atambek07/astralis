# ASTRALIS + IMPACT — локальная сборка и запуск.
# Комментарии в Makefile — русские, имена целей — английские.

PY := .venv/bin/python
PIP := .venv/bin/pip

.PHONY: setup data backend frontend test dev clean

# Создать окружение и установить все зависимости (Python + Node).
setup:
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -r data_pipeline/requirements.txt -r backend/requirements.txt
	npm --prefix frontend install

# Собрать офлайн-бандл из data_pipeline (SQLite, JSONL, JSON)
# и продублировать JSON/JSONL в статическое зеркало фронтенда.
data:
	$(PY) -m data_pipeline.build_offline_bundle
	mkdir -p frontend/public/data/provenance frontend/public/data/synthetic frontend/public/data/clinical
	cp data_bundle/*.json data_bundle/*.jsonl frontend/public/data/
	cp data_bundle/provenance/*.json frontend/public/data/provenance/ 2>/dev/null || true
	cp data_bundle/synthetic/*.json frontend/public/data/synthetic/ 2>/dev/null || true
	cp data_bundle/clinical/*.json frontend/public/data/clinical/ 2>/dev/null || true

# Запустить FastAPI на порту 8000.
backend:
	$(PY) -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

# Запустить Vite dev-server на порту 5173.
frontend:
	npm --prefix frontend run dev

# Прогнать Python-тесты и TypeScript-тесты.
test:
	$(PY) -m pytest tests -q
	npm --prefix frontend test

# Параллельно поднять backend и frontend для локальной демонстрации.
dev:
	$(MAKE) -j2 backend frontend

# Удалить виртуальное окружение и артефакты сборки.
clean:
	rm -rf .venv frontend/node_modules frontend/dist .pytest_cache
