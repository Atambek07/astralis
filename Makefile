# ASTRALIS + IMPACT — локальная сборка и запуск.
# Комментарии в Makefile — русские, имена целей — английские.

PY := .venv/bin/python
PIP := .venv/bin/pip

.PHONY: setup data backend frontend simulate test dev clean

# Создать окружение и установить все зависимости (Python + Node).
setup:
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -r data_pipeline/requirements.txt -r backend/requirements.txt
	npm --prefix frontend install

# Собрать офлайн-бандл из data_pipeline (SQLite, JSONL, JSON).
# Бандл сам создаёт и актуализирует статическое зеркало frontend/public/data.
data:
	$(PY) -m data_pipeline.build_offline_bundle

# Запустить демонстрацию гибридного симулятора.
simulate:
	$(PY) -m simulation_engine.cli --duration-seconds 3600 --export-dir simulation_exports --format jsonl --summary

# Запустить FastAPI на порту 8000.
backend:
	$(PY) -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

# Запустить демонстрацию гибридного симулятора.
simulate:
	$(PY) -m simulation_engine.cli --duration-seconds 3600 --export-dir simulation_exports --format jsonl --summary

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
