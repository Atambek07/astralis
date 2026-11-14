"""Реестр наборов данных OSDR и их модальностей.

Не каждый набор является непрерывной телеметрией: омиксные, лабораторные,
микробиомные и environmental datasets должны получать отдельную модальность.
Реализация — Data-agent (SPEC 1).
"""

from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import DataModality, NasaDatasetRecord, VerificationStatus  # noqa: E402

REGISTRY_PATH: Path = Path(__file__).resolve().parents[2] / "data_bundle" / "provenance" / "dataset_registry.json"
MIN_SUBJECTS_FOR_BASELINE: int = 3
MIN_TIMEPOINTS_FOR_TREND: int = 3


def build_registry(study_ids: list[str]) -> list[NasaDatasetRecord]:
    """Построить реестр датасетов из фактических индексов файлов OSDR."""
    raise NotImplementedError("SPEC 1: implement dataset registry build.")


def register_dataset(record: NasaDatasetRecord) -> None:
    """Добавить или обновить запись датасета с сохранением provenance."""
    raise NotImplementedError("SPEC 1: implement dataset registration.")


def find_datasets_by_modality(modality: DataModality) -> list[NasaDatasetRecord]:
    """Найти датасеты конкретной модальности."""
    raise NotImplementedError("SPEC 1: implement modality search.")


def mark_verified(dataset_id: str, *, status: VerificationStatus) -> None:
    """Обновить VerificationStatus после инспекции файлов."""
    raise NotImplementedError("SPEC 1: implement verification status update.")


def export_registry(destination: Path = REGISTRY_PATH) -> Path:
    """Экспортировать реестр в JSON рядом с provenance-манифестом."""
    raise NotImplementedError("SPEC 1: implement registry export.")
