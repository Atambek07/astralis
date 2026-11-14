"""Коннектор к публичным S3-ресурсам OSDR.

ВАЖНО: имя bucket и prefix НЕЛЬЗЯ угадывать. Они должны извлекаться из
метаданных OSDR или конфигурации окружения. Если bucket не подтверждён,
функции обязаны вернуть FallbackStatus.UNAVAILABLE. Реализация — SPEC 1.
"""

from __future__ import annotations

from pathlib import Path

# Bucket задаётся окружением, пока публичный bucket не подтверждён метаданными.
S3_BUCKET_ENV_VAR: str = "OSDR_S3_BUCKET"
S3_PREFIX_ENV_VAR: str = "OSDR_S3_PREFIX"
S3_REGION_ENV_VAR: str = "OSDR_S3_REGION"
S3_ENDPOINT_ENV_VAR: str = "OSDR_S3_ENDPOINT"
REQUEST_TIMEOUT_SEC: int = 60
MAX_KEYS_PER_PAGE: int = 1000


def resolve_public_bucket(study_metadata: dict[str, object]) -> str | None:
    """Извлечь подтверждённый публичный bucket из метаданных; иначе None."""
    raise NotImplementedError("SPEC 1: implement S3 bucket resolution.")


def list_public_objects(
    prefix: str,
    *,
    bucket: str | None = None,
) -> list[dict[str, object]]:
    """Перечислить объекты публичного S3-prefix без учётных данных."""
    raise NotImplementedError("SPEC 1: implement S3 object listing.")


def download_public_object(
    key: str,
    destination: Path,
    *,
    bucket: str | None = None,
    expected_sha256: str | None = None,
) -> dict[str, object]:
    """Скачать объект S3 с проверкой размера и checksum."""
    raise NotImplementedError("SPEC 1: implement S3 object download.")


def object_metadata(key: str, *, bucket: str | None = None) -> dict[str, object]:
    """Вернуть размер, ETag и contentType объекта S3."""
    raise NotImplementedError("SPEC 1: implement S3 HEAD request.")
