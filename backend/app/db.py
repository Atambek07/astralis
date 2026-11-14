"""Слой доступа к офлайн-базе SQLite.

Файл принадлежит Backend-agent (SPEC 2).
Все запросы читают только data_bundle/astronaut_health.db.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

# Путь по умолчанию: backend/app/db.py -> astralis/data_bundle/astronaut_health.db
DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data_bundle" / "astronaut_health.db"

# Таблицы, которые обязана создать Data-agent (SPEC 1).
REQUIRED_TABLES: tuple[str, ...] = (
    "astronaut_profiles",
    "daily_telemetry",
    "stream_ticks",
    "events",
    "protocols",
    "baselines",
    "study_catalog",
    "dataset_catalog",
    "provenance_records",
    "synthetic_config",
)


def connect(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Открыть соединение только для чтения с включённым row_factory."""
    raise NotImplementedError("SPEC 2: implement read-only SQLite connection.")


def assert_schema(conn: sqlite3.Connection) -> None:
    """Проверить наличие всех обязательных таблиц из REQUIRED_TABLES."""
    raise NotImplementedError("SPEC 2: validate bundle schema before serving.")


def fetch_crew(conn: sqlite3.Connection) -> list[dict[str, object]]:
    """Вернуть профили экипажа."""
    raise NotImplementedError("SPEC 2: implement crew query.")


def fetch_daily_telemetry(
    conn: sqlite3.Connection,
    astronaut_id: str,
    from_day: int,
    to_day: int,
) -> list[dict[str, object]]:
    """Вернуть суточную серию за указанный диапазон дней."""
    raise NotImplementedError("SPEC 2: implement daily telemetry query.")


def fetch_stream_ticks(conn: sqlite3.Connection, astronaut_id: str) -> list[dict[str, object]]:
    """Вернуть все 3 600 тиков потоковой телеметрии."""
    raise NotImplementedError("SPEC 2: implement stream query.")


def fetch_baselines(conn: sqlite3.Connection, astronaut_id: str) -> list[dict[str, object]]:
    """Вернуть базовые линии Phase 1 и Phase 2."""
    raise NotImplementedError("SPEC 2: implement baseline query.")


def fetch_protocols(conn: sqlite3.Connection) -> list[dict[str, object]]:
    """Вернуть протоколы стабилизации."""
    raise NotImplementedError("SPEC 2: implement protocol query.")


def fetch_study_catalog(conn: sqlite3.Connection) -> list[dict[str, object]]:
    """Вернуть каталог проверенных исследований NASA OSDR."""
    raise NotImplementedError("SPEC 2: implement study catalog query.")


def fetch_provenance(conn: sqlite3.Connection, provenance_id: str) -> dict[str, object] | None:
    """Вернуть provenance-запись по ID или None."""
    raise NotImplementedError("SPEC 2: implement provenance query.")
