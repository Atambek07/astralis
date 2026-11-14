"""Контроль качества: пропуски, единицы, диапазоны, время, полнота.

Ключевое правило медицинской безопасности: неполные данные не могут быть
автоматически классифицированы как GREEN. SPEC 1.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import QualityStatus  # noqa: E402

MIN_DATA_COMPLETENESS_PCT: float = 70.0
MIN_BASELINE_SAMPLE_DAYS: int = 7
MAX_PLAUSIBLE_GAP_SECONDS: int = 300
PHYSIOLOGICAL_RANGES: dict[str, tuple[float, float]] = {
    "hr": (20.0, 250.0),
    "hrv_rmssd": (0.0, 300.0),
    "spo2": (50.0, 100.0),
    "systolic_bp": (50.0, 260.0),
    "diastolic_bp": (20.0, 160.0),
    "temp_c": (30.0, 45.0),
    "resp_rate": (4.0, 60.0),
    "cabin_ppco2": (0.0, 20.0),
    "radiation_dose_rate": (0.0, 1000.0),
    "iop_mmhg": (0.0, 60.0),
    "pvt_slowest10_rt": (100.0, 1000.0),
}


@dataclass(frozen=True)
class QualityReport:
    """Результат проверки качества одного набора или записи."""

    completeness_pct: float
    missing_metrics: list[str] = field(default_factory=list)
    invalid_units: list[str] = field(default_factory=list)
    out_of_range_metrics: list[str] = field(default_factory=list)
    quality_status: QualityStatus = QualityStatus.NOT_ASSESSED
    messages: list[str] = field(default_factory=list)


def check_completeness(required: list[str], observed: dict[str, object]) -> QualityReport:
    """Рассчитать полноту и список отсутствующих метрик."""
    raise NotImplementedError("SPEC 1: implement completeness checks.")


def check_units(metrics: dict[str, str | None]) -> QualityReport:
    """Проверить единицы и пометить INVALID_UNIT без попыток угадать масштаб."""
    raise NotImplementedError("SPEC 1: implement unit checks.")


def check_ranges(values: dict[str, float | None]) -> QualityReport:
    """Проверить физиологические диапазоны, не исправляя значения автоматически."""
    raise NotImplementedError("SPEC 1: implement range checks.")


def check_timestamps(timestamps: list[str | None]) -> QualityReport:
    """Проверить монотонность и разрывы; отсутствие времени — MISSING, не now()."""
    raise NotImplementedError("SPEC 1: implement timestamp checks.")


def check_baseline_sufficiency(sample_days: int, sample_size: int) -> QualityStatus:
    """Вернуть INSUFFICIENT_BASELINE, если наблюдений мало для расчёта."""
    raise NotImplementedError("SPEC 1: implement baseline sufficiency check.")


def assess_quality(reports: list[QualityReport]) -> QualityReport:
    """Свести проверки в единый QualityStatus по худшему результату."""
    raise NotImplementedError("SPEC 1: implement quality aggregation.")
