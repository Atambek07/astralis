"""Менеджер загрузки с обязательным кэш-фолбэком.

Если сеть или файл недоступны, используются кэшированные данные, а результат
явно помечается FallbackStatus. Молчаливая подмена запрещена. SPEC 1.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import FallbackStatus  # noqa: E402

DOWNLOAD_CACHE_DIR: Path = Path(__file__).resolve().parents[1] / "cache" / "downloads"
MAX_CONCURRENT_DOWNLOADS: int = 4
MAX_RETRIES: int = 3
RETRY_BACKOFF_SEC: float = 2.0


@dataclass(frozen=True)
class DownloadResult:
    """Результат загрузки с явным статусом деградации."""

    path: Path | None
    source_url: str
    fallback_status: FallbackStatus
    sha256: str | None
    from_cache: bool
    error: str | None


def download_with_cache(
    source_url: str,
    destination: Path,
    *,
    expected_sha256: str | None = None,
    allow_cache: bool = True,
) -> DownloadResult:
    """Скачать файл; при ошибке вернуть кэш с CACHE_FALLBACK или UNAVAILABLE."""
    raise NotImplementedError("SPEC 1: implement download with cache fallback.")


def download_many(
    requests: list[tuple[str, Path]],
    *,
    allow_cache: bool = True,
) -> list[DownloadResult]:
    """Загрузить несколько файлов с ограничением параллелизма."""
    raise NotImplementedError("SPEC 1: implement batch download.")


def report_fallback(results: list[DownloadResult]) -> FallbackStatus:
    """Свести статусы загрузки в один статус для манифеста бандла."""
    raise NotImplementedError("SPEC 1: implement fallback aggregation.")


def atomic_write_bytes(destination: Path, payload: bytes) -> Path:
    """Записать файл через временный путь и атомарное переименование."""
    raise NotImplementedError("SPEC 1: implement atomic write.")
