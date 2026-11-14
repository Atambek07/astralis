"""Прогнозный движок IMPACT.

Краткосрочные горизонты +5/+15/+30 минут по потоковой телеметрии и
долгосрочная траектория миссии +7/+30/+90 дней.

Реализация принадлежит Backend-agent (SPEC 2).
Константы синхронизированы с frontend/src/lib/impactPredictor.ts.
"""

from __future__ import annotations

from collections.abc import Sequence

from .schemas import (
    DailyTelemetryLog,
    ImpactForecast,
    PhaseBaseline,
    QualityStatus,
    StreamTick,
    ThresholdSource,
    TimeToThresholdAlert,
)

# --- Краткосрочная модель ---
ROLLING_WINDOW_SECONDS: int = 60
VELOCITY_DECAY_TAU_SECONDS: float = 30.0   # экспоненциальный вес давности точки
SHORT_HORIZONS_MINUTES: tuple[int, ...] = (5, 15, 30)
TTT_MAX_HORIZON_SECONDS: int = 6 * 3600     # дальше порог не прогнозируем

# --- Кросс-системная связка при гиперкапнии ---
CO2_COUPLING_THRESHOLD_MMHG: float = 3.0
CO2_TO_PVT_MS_PER_MMHG: float = 18.0       # dPVT / dppCO2
CO2_TO_HRV_MS_PER_MMHG: float = -3.5       # dHRV / dppCO2
CO2_TO_HR_BPM_PER_MMHG: float = 2.2        # dHR / dppCO2

# --- Пороги для Time-to-Threshold ---
CO2_YELLOW_MMHG: float = 3.0
CO2_RED_MMHG: float = 7.6
HR_YELLOW_BPM: float = 100.0
HR_RED_BPM: float = 130.0
SPO2_YELLOW_PCT: float = 95.0
SPO2_RED_PCT: float = 92.0
PVT_YELLOW_DELTA_MS: float = 45.0
PVT_RED_DELTA_MS: float = 120.0
HRV_YELLOW_DELTA_MS: float = -6.0
MFI_YELLOW: float = 35.0
MFI_RED: float = 60.0

# --- Долгосрочная модель ---
LONG_HORIZONS_DAYS: tuple[int, ...] = (7, 30, 90)
VO2MAX_FLIGHT_MINIMUM: float = 36.5               # NASA flight minimum
VO2MAX_DECAY_PER_MISSED_ARED_DAY: float = 0.18    # mL/kg/min за пропущенный день
RADIATION_MISSION_BUDGET_MSV: float = 600.0       # демонстрационный ALARA-бюджет
GCR_DAILY_DOSE_MSV: float = 0.48                  # среднесуточный GCR
SANS_LOGISTIC_INTERCEPT: float = -3.0
SANS_LOGISTIC_FLUID_COEF: float = 0.9
SANS_LOGISTIC_IOP_COEF: float = 0.10
SANS_LOGISTIC_DAY_COEF: float = 0.006

# --- Физиологические границы для клиппинга прогноза ---
BOUNDS: dict[str, tuple[float, float]] = {
    "cabin_ppco2": (0.0, 20.0),
    "hr": (20.0, 250.0),
    "hrv_rmssd": (0.0, 300.0),
    "spo2": (50.0, 100.0),
    "pvt_slowest10_rt": (100.0, 1000.0),
    "mfi_risk_score": (0.0, 100.0),
    "vo2max_ml_kg_min": (0.0, 100.0),
    "cumulative_radiation_msv": (0.0, 5000.0),
}

OUTPUT_DECIMALS: int = 3

# --- Версия модели, доверие и интервалы неопределённости ---
MODEL_VERSION: str = "astralis-impact-0.2.0"
LOW_CONFIDENCE_THRESHOLD: float = 0.60
MIN_DATA_COMPLETENESS_PCT: float = 70.0
MIN_VELOCITY_EPSILON: float = 1e-9
PREDICTION_INTERVAL_Z: float = 1.96
MAX_FORECAST_HORIZON_DAYS: int = 90

# Происхождение порогов: часть опубликована NASA, часть — демонстрационная.
THRESHOLD_SOURCE_BY_METRIC: dict[str, ThresholdSource] = {
    "cabin_ppco2": ThresholdSource.NASA_PUBLISHED,
    "hr": ThresholdSource.RESEARCH_REFERENCE,
    "hrv_rmssd": ThresholdSource.RESEARCH_REFERENCE,
    "spo2": ThresholdSource.NASA_PUBLISHED,
    "pvt_slowest10_rt": ThresholdSource.RESEARCH_REFERENCE,
    "mfi_risk_score": ThresholdSource.PROJECT_SIMULATION,
    "vo2max_ml_kg_min": ThresholdSource.NASA_PUBLISHED,
    "cumulative_radiation_msv": ThresholdSource.PROJECT_SIMULATION,
}

# Явные причины, по которым прогноз нельзя считать надёжным.
LOW_CONFIDENCE_REASONS: tuple[str, ...] = (
    "insufficient_history",
    "insufficient_baseline",
    "missing_metrics",
    "zero_or_negative_velocity",
    "already_crossed_threshold",
)


def compute_prediction_interval(
    predicted_value: float,
    residual_std: float,
    *,
    confidence_z: float = PREDICTION_INTERVAL_Z,
    bounds: tuple[float, float] | None = None,
) -> tuple[float, float]:
    """Построить нижнюю и верхнюю границы прогноза и клиппировать их."""
    raise NotImplementedError("SPEC 2: implement prediction interval.")


def is_low_confidence(confidence_score: float) -> bool:
    """True, если доверие ниже LOW_CONFIDENCE_THRESHOLD."""
    raise NotImplementedError("SPEC 2: implement low-confidence predicate.")


def assess_forecast_quality(
    history: Sequence[StreamTick],
    baseline: PhaseBaseline,
    missing_metrics: list[str],
) -> tuple[float, QualityStatus, bool]:
    """Вернуть confidence_score, QualityStatus и флаг low-confidence."""
    raise NotImplementedError("SPEC 2: implement forecast quality assessment.")


def estimate_velocity(history: Sequence[StreamTick], metric: str) -> float:
    """Взвешенный МНК-наклон метрики за последние 60 секунд (единицы/секунду)."""
    raise NotImplementedError("SPEC 2: implement damped rolling velocity.")


def project_metric(
    current_value: float,
    velocity_per_second: float,
    horizon_minutes: int,
    bounds: tuple[float, float],
) -> float:
    """Линейная экстраполяция с клиппингом в физиологические границы."""
    raise NotImplementedError("SPEC 2: implement metric projection.")


def apply_co2_coupling(
    ppco2_predicted: float,
    pvt_predicted: float,
    hrv_predicted: float,
    hr_predicted: float,
) -> tuple[float, float, float]:
    """Применить кросс-системную связку CO2 -> PVT/HRV/HR."""
    raise NotImplementedError("SPEC 2: implement CO2 coupling.")


def compute_time_to_threshold(
    current_value: float,
    velocity_per_second: float,
    threshold: float,
    risk_increases_with_metric: bool,
) -> int:
    """TTT в секундах; -1, если порог не достигается в горизонте модели."""
    raise NotImplementedError("SPEC 2: implement Time-to-Threshold.")


def build_time_to_threshold_alerts(
    tick: StreamTick,
    baseline: PhaseBaseline,
    velocities: dict[str, float],
    current_mfi: float,
) -> list[TimeToThresholdAlert]:
    """Собрать список пороговых предупреждений для UI-отсчёта."""
    raise NotImplementedError("SPEC 2: implement threshold alerts.")


def build_short_term_horizons(
    tick: StreamTick,
    baseline: PhaseBaseline,
    history: Sequence[StreamTick],
) -> list[dict[str, object]]:
    """Рассчитать прогнозы на +5, +15 и +30 минут."""
    raise NotImplementedError("SPEC 2: implement short-term horizons.")


def project_vo2max(current_vo2max: float, missed_ared_days: int) -> float:
    """Долгосрочный дрейф VO2max: -0.18 mL/kg/min за пропущенный ARED-день."""
    raise NotImplementedError("SPEC 2: implement VO2max trajectory.")


def project_radiation(
    cumulative_radiation_msv: float,
    horizon_days: int,
    spe_dose_msv: float = 0.0,
) -> tuple[float, float]:
    """Вернуть (cumulative_msv, remaining_budget_pct) на горизонте."""
    raise NotImplementedError("SPEC 2: implement radiation trajectory.")


def project_sans_risk(
    fluid_shift_index: float,
    iop_mmhg: float,
    horizon_days: int,
) -> float:
    """Логистическая вероятность SANS на горизонте (калибровка OSD-815..818)."""
    raise NotImplementedError("SPEC 2: implement SANS risk trajectory.")


def build_long_term_trajectory(
    latest_daily: DailyTelemetryLog,
    horizon_days: tuple[int, ...] = LONG_HORIZONS_DAYS,
) -> list[dict[str, object]]:
    """Построить траекторию миссии +7/+30/+90 дней."""
    raise NotImplementedError("SPEC 2: implement long-term trajectory.")


def build_impact_forecast(
    tick: StreamTick,
    baseline: PhaseBaseline,
    history: Sequence[StreamTick],
    latest_daily: DailyTelemetryLog,
    current_mfi: float,
) -> ImpactForecast:
    """Собрать полный ImpactForecast."""
    raise NotImplementedError("SPEC 2: implement impact forecast assembly.")
