"""Нормализация единиц, времени, субъектов и значений.

Правило: отсутствующее значение остаётся None и помечается QualityStatus.MISSING.
Никакая импутация не выполняется без отдельного флага и provenance. SPEC 1.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import QualityStatus  # noqa: E402

UCUM_UNITS: dict[str, str] = {
    "bpm": "/min",
    "beats_per_minute": "/min",
    "ms": "ms",
    "mmhg": "mm[Hg]",
    "c": "Cel",
    "celsius": "Cel",
    "percent": "%",
    "mSv/h": "mSv/h",
    "ml/kg/min": "mL/kg/min",
}


@dataclass(frozen=True)
class NormalizedMeasurement:
    """Нормализованное измерение с сохранением исходного значения."""

    metric_key: str
    original_value: str | None
    original_unit: str | None
    normalized_value: float | None
    normalized_unit: str | None
    quality_status: QualityStatus
    method: str


def normalize_unit(unit: str | None) -> str | None:
    """Привести единицу к UCUM; вернуть None, если единица неизвестна/отсутствует."""
    raise NotImplementedError("SPEC 1: implement UCUM unit normalization.")


def normalize_timestamp(
    raw_timestamp: str | None,
    *,
    source_timezone: str | None = None,
) -> str | None:
    """Привести время к ISO-8601 UTC; не подставлять время, если его нет."""
    raise NotImplementedError("SPEC 1: implement timestamp normalization.")


def normalize_subject_identifier(
    raw_subject_id: str | None,
    *,
    study_id: str,
    allow_pseudonymization: bool = True,
) -> str | None:
    """Псевдонимизировать субъекта детерминированно и сохранить mapping."""
    raise NotImplementedError("SPEC 1: implement subject identifier handling.")


def normalize_measurement(
    metric_key: str,
    original_value: str | None,
    original_unit: str | None,
) -> NormalizedMeasurement:
    """Нормализовать одно измерение, сохранив original_value без изменений."""
    raise NotImplementedError("SPEC 1: implement measurement normalization.")


def normalize_table(
    rows: list[dict[str, object]],
    *,
    metric_units: dict[str, str] | None = None,
) -> list[NormalizedMeasurement]:
    """Нормализовать таблицу измерений без молчаливого заполнения пропусков."""
    raise NotImplementedError("SPEC 1: implement table normalization.")
