"""Коннектор к OSDR REST API (GLOpenAPI).

Проверено вручную 2026-11-14: endpoint метаданных принимает ЧИСЛОВОЙ ID
(`/osdr/data/osd/meta/569`), а не строку `OSD-569`; префиксный вариант
возвращает `hits: 0`. Data-agent обязан сохранить это поведение и добавить
кэш-фолбэк. Реализация — SPEC 1.
"""

from __future__ import annotations

import re

# Базовый адрес и проверенные пути OSDR.
OSDR_BASE_URL: str = "https://osdr.nasa.gov"
STUDY_META_PATH: str = "/osdr/data/osd/meta/{study_number}"
STUDY_FILES_PATH: str = "/osdr/data/osd/files/{study_number}"
SEARCH_PATH: str = "/osdr/data/search"

STUDY_ID_PATTERN: re.Pattern[str] = re.compile(r"^OSD-(\d+)$")
REQUEST_TIMEOUT_SEC: int = 30
MAX_RETRIES: int = 3
RETRY_BACKOFF_SEC: float = 1.5
RATE_LIMIT_PER_MINUTE: int = 30


def normalize_study_identifier(study_id: str) -> str:
    """Преобразовать `OSD-569` в числовой ID `569`, который понимает API.

    Raises:
        ValueError: если идентификатор не соответствует формату OSD-<число>.
    """
    raise NotImplementedError("SPEC 1: implement OSDR identifier normalization.")


def fetch_study_metadata(
    study_id: str,
    *,
    use_cache: bool = True,
    force_refresh: bool = False,
) -> dict[str, object]:
    """Получить метаданные исследования с кэш-фолбэком.

    Возвращает сырой JSON OSDR и должен явно сообщать FallbackStatus.
    """
    raise NotImplementedError("SPEC 1: implement OSDR study metadata fetch.")


def fetch_study_file_index(
    study_id: str,
    *,
    use_cache: bool = True,
) -> dict[str, object]:
    """Получить индекс публичных файлов исследования."""
    raise NotImplementedError("SPEC 1: implement OSDR file index fetch.")


def search_osdr(
    query: str,
    *,
    page_size: int = 25,
    page_number: int = 1,
) -> dict[str, object]:
    """Выполнить поиск по каталогу OSDR без предположений о содержимом."""
    raise NotImplementedError("SPEC 1: implement OSDR search.")


def probe_api_health() -> bool:
    """Проверить доступность OSDR API для выбора online/offline режима."""
    raise NotImplementedError("SPEC 1: implement OSDR connectivity probe.")
