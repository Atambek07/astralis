"""Извлечение признаков из разнородных NASA-датасетов.

Омиксные, лабораторные и environmental наборы не обязаны содержать временные
ряды. Извлечение признаков обязано сохранять provenance каждого значения. SPEC 1.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import (
    DailyTelemetryLog,
    LaboratoryPanel,
    ProvenanceRecord,
    QualityStatus,
)

FEATURE_SCHEMA_VERSION: str = "1.0.0"


def extract_daily_features(
    normalized_rows: list[dict[str, object]],
    *,
    subject_id: str,
    study_id: str,
) -> list[DailyTelemetryLog]:
    """Построить суточные признаки только там, где есть подтверждённые измерения."""
    raise NotImplementedError("SPEC 1: implement daily feature extraction.")


def extract_lab_features(
    normalized_rows: list[dict[str, object]],
    *,
    subject_id: str,
    study_id: str,
    panel_type: str,
) -> list[LaboratoryPanel]:
    """Извлечь лабораторные панели из CBC/CMP/cytokine наборов OSDR."""
    raise NotImplementedError("SPEC 1: implement lab feature extraction.")


def extract_baseline_features(
    daily_rows: Sequence[DailyTelemetryLog],
    *,
    mission_phase: str,
) -> dict[str, float]:
    """Рассчитать фазовые статистики только по валидным наблюдениям."""
    raise NotImplementedError("SPEC 1: implement baseline feature extraction.")


def derive_mfi_inputs(
    daily: DailyTelemetryLog,
    baseline: dict[str, float],
) -> dict[str, float | None]:
    """Подготовить входы MFI; отсутствующие значения остаются None."""
    raise NotImplementedError("SPEC 1: implement MFI input derivation.")


def build_feature_provenance(
    metric_key: str,
    original: ProvenanceRecord,
    *,
    normalized_value: float | None,
    method: str,
    quality_status: QualityStatus,
) -> ProvenanceRecord:
    """Создать NASA_DERIVED provenance-запись с ссылкой derived_from."""
    raise NotImplementedError("SPEC 1: implement feature provenance construction.")


def assert_no_fabricated_values(records: Sequence[ProvenanceRecord]) -> None:
    """Проверить, что отсутствующие поля не заполнены выдуманными значениями."""
    raise NotImplementedError("SPEC 1: implement anti-fabrication validation.")
