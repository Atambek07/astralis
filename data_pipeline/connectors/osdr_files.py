"""Доступ к публичным файлам OSDR и локальному кэшу.

Оригинальные файлы NASA сохраняются отдельно от обработанных и синтетических
данных: `data_bundle/raw/nasa/`. Реализация — Data-agent (SPEC 1).
"""

from __future__ import annotations

from pathlib import Path

# Каталоги хранения: оригиналы NASA не смешиваются с processed и synthetic.
RAW_NASA_DIR: Path = Path(__file__).resolve().parents[2] / "data_bundle" / "raw" / "nasa"
CACHE_DIR: Path = Path(__file__).resolve().parents[1] / "cache" / "osdr_files"

# Ограничения на скачивание.
REQUEST_TIMEOUT_SEC: int = 60
CHUNK_SIZE_BYTES: int = 1024 * 1024
MAX_FILE_SIZE_BYTES: int = 20 * 1024 * 1024 * 1024  # 20 GiB
ALLOWED_SCHEMES: tuple[str, ...] = ("https",)


def list_public_files(study_id: str) -> list[dict[str, object]]:
    """Вернуть публичные файлы исследования с метаданными и checksum."""
    raise NotImplementedError("SPEC 1: implement public file listing.")


def download_file(
    source_url: str,
    destination: Path,
    *,
    expected_sha256: str | None = None,
    use_cache: bool = True,
) -> dict[str, object]:
    """Скачать файл атомарно, проверить checksum и сообщить FallbackStatus."""
    raise NotImplementedError("SPEC 1: implement atomic file download.")


def verify_checksum(path: Path, expected_sha256: str) -> bool:
    """Проверить SHA-256 файла; не изменять оригинал."""
    raise NotImplementedError("SPEC 1: implement checksum verification.")


def build_file_manifest(study_id: str) -> list[dict[str, object]]:
    """Собрать манифест файлов: URL, размер, checksum, формат, статус."""
    raise NotImplementedError("SPEC 1: implement file manifest.")


def copy_redistributable_raw_files(study_id: str) -> list[Path]:
    """Скопировать в raw/nasa только файлы, разрешённые к распространению."""
    raise NotImplementedError("SPEC 1: implement redistribution-aware copy.")
