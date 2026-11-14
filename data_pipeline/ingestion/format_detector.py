"""Определение формата файлов и модальности данных.

OSDR содержит CSV/TSV, JSON, XLSX, архивы, FASTQ/матрицы и PDF. Нельзя
предполагать, что файл является таблицей витальных показателей. SPEC 1.
"""

from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import DataModality  # noqa: E402

SUPPORTED_FORMATS: tuple[str, ...] = (
    "csv",
    "tsv",
    "json",
    "jsonl",
    "xlsx",
    "parquet",
    "hdf5",
    "fastq",
    "mtx",
    "zip",
    "pdf",
    "unknown",
)

TABULAR_FORMATS: tuple[str, ...] = ("csv", "tsv", "xlsx", "parquet")
OMICS_FORMATS: tuple[str, ...] = ("fastq", "mtx", "hdf5", "csv", "tsv")
MAGIC_BYTES: dict[str, bytes] = {
    "zip": b"PK\x03\x04",
    "hdf5": b"\x89HDF\r\n\x1a\n",
    "pdf": b"%PDF-",
}


def detect_file_format(path: Path) -> str:
    """Определить формат по расширению и magic bytes; вернуть unknown при сомнении."""
    raise NotImplementedError("SPEC 1: implement file format detection.")


def detect_modality(file_name: str, metadata: dict[str, object] | None = None) -> DataModality:
    """Определить модальность по имени файла и метаданным, без догадок о содержимом."""
    raise NotImplementedError("SPEC 1: implement modality detection.")


def extract_units_hint(path: Path) -> list[str]:
    """Извлечь подсказки о единицах из заголовков/метаданных, ничего не выдумывая."""
    raise NotImplementedError("SPEC 1: implement unit hint extraction.")


def is_text_tabular(path: Path) -> bool:
    """Проверить, является ли файл текстовой таблицей с разделителем."""
    raise NotImplementedError("SPEC 1: implement tabular text check.")


def describe_file(path: Path) -> dict[str, object]:
    """Вернуть формат, размер, checksum и предполагаемую модальность."""
    raise NotImplementedError("SPEC 1: implement file description.")
