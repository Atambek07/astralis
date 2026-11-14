"""Фазо-зависимый движок сортировки: Z-оценки, MFI и GREEN/YELLOW/RED.

Реализация принадлежит Backend-agent (SPEC 2).
Числовые константы ниже — ЕДИНЫЙ ИСТОЧНИК для frontend/src/lib/triageEngine.ts.
Менять их можно только вместе с TypeScript-зеркалом и AGENTS.md.

Медицинская безопасность: неполный набор данных или недостаточная базовая
линия дают INSUFFICIENT_DATA, а не автоматический GREEN.
"""

from __future__ import annotations

from dataclasses import dataclass

from .schemas import PhaseBaseline, QualityStatus, StreamTick, ThresholdSource, TriageStatus

# --- Веса и шкала MFI (см. AGENTS.md, раздел 3.1) ---
MFI_WEIGHTS: dict[str, float] = {
    "hr": 0.15,
    "hrv_rmssd": 0.20,
    "pvt_slowest10_rt": 0.25,
    "sleep": 0.15,
    "co2": 0.25,
}
MFI_SCALE: float = 100.0 / 3.0

# --- Диапазон субшкал и делители ---
MAX_SUBSCORE: float = 3.0
HR_DIVISOR: float = 4.0
HRV_DIVISOR: float = 6.0
PVT_DIVISOR: float = 45.0
SLEEP_DIVISOR: float = 2.0
CO2_DIVISOR: float = 1.5

# --- Опорные значения ---
SLEEP_EFFICIENCY_BASELINE: float = 91.8   # NLSP SLEEP zsac006
CO2_BASELINE_MMHG: float = 2.5            # номинальная кабина
CO2_FUSION_THRESHOLD: float = 3.0         # порог нейрокогнитивной связки
IOP_SANS_THRESHOLD: float = 21.0          # mmHg

# --- Бонусы мультисигнальной фузии ---
FUSION_NEURO_DELTA: float = 15.0
FUSION_SANS_DELTA: float = 10.0

# --- Границы светофора (locked; менять только через Architect) ---
MFI_YELLOW_THRESHOLD: float = 35.0
MFI_RED_THRESHOLD: float = 60.0

# --- Жёсткие RED-оверрайды ---
RED_PPCO2_MMHG: float = 7.6               # ISS Flight Rule B17-5
RED_SPO2_PCT: float = 92.0
RED_HR_BPM: float = 130.0
RED_DOSE_RATE_MSV_H: float = 1.0          # острая солнечная протонная вспышка

# --- Правило округления для паритета Python/TypeScript ---
OUTPUT_DECIMALS: int = 3

# --- Версия модели и пороги безопасности данных ---
MODEL_VERSION: str = "astralis-triage-0.2.0"
MIN_DATA_COMPLETENESS_PCT: float = 70.0
MIN_BASELINE_SAMPLE_DAYS: int = 7
MIN_CONFIDENCE_FOR_GREEN: float = 0.70
MFI_THRESHOLD_SOURCE: ThresholdSource = ThresholdSource.PROJECT_SIMULATION

# Метрики, без которых MFI нельзя считать полноценным.
REQUIRED_TRIAGE_METRICS: tuple[str, ...] = (
    "hr",
    "hrv_rmssd",
    "spo2",
    "cabin_ppco2",
    "pvt_slowest10_rt",
    "iop_mmhg",
)


@dataclass(frozen=True)
class MfiResult:
    """Внутренний результат расчёта MFI (не сериализуется напрямую)."""

    mfi_risk_score: float
    triage_status: TriageStatus
    subscores: dict[str, float]
    fusion_delta: float
    override_reason: str | None
    active_fusion_patterns: list[str]
    requires_eva_hold: bool
    data_completeness_pct: float
    missing_metrics: list[str]
    confidence_score: float
    data_quality_status: QualityStatus
    requires_human_review: bool
    model_version: str
    threshold_source: ThresholdSource


def assess_data_completeness(
    tick: StreamTick,
    baseline: PhaseBaseline,
) -> tuple[float, list[str]]:
    """Вернуть процент полноты и список отсутствующих/невалидных метрик.

    Нулевые значения не считаются отсутствующими; проверяются реальные поля
    и корректность единиц/базовой линии.
    """
    raise NotImplementedError("SPEC 2: implement data completeness assessment.")


def is_baseline_sufficient(baseline: PhaseBaseline) -> bool:
    """Проверить sample_days, sample_size и полноту базовой линии."""
    raise NotImplementedError("SPEC 2: implement baseline sufficiency gate.")


def map_status_with_quality(
    mfi_score: float,
    *,
    data_completeness_pct: float,
    baseline_sufficient: bool,
    confidence_score: float,
) -> TriageStatus:
    """Вернуть INSUFFICIENT_DATA при неполных данных, иначе обычный светофор."""
    raise NotImplementedError("SPEC 2: implement quality-aware status mapping.")


def requires_human_review(
    status: TriageStatus,
    *,
    confidence_score: float,
    override_reason: str | None,
) -> bool:
    """Требовать проверку человеком для RED, INSUFFICIENT_DATA и низкого доверия."""
    raise NotImplementedError("SPEC 2: implement human-review gate.")


def compute_subscores(
    tick: StreamTick,
    baseline: PhaseBaseline,
    sleep_efficiency_pct: float,
) -> dict[str, float]:
    """Рассчитать субшкалы s_HR, s_HRV, s_PVT, s_Sleep, s_CO2 в диапазоне [0, 3]."""
    raise NotImplementedError("SPEC 2: implement MFI subscores.")


def compute_fusion_delta(
    tick: StreamTick,
    subscores: dict[str, float],
    visual_symptoms: bool,
) -> tuple[float, list[str]]:
    """Рассчитать Delta_fusion и список активных паттернов фузии."""
    raise NotImplementedError("SPEC 2: implement fusion rules.")


def evaluate_red_overrides(
    tick: StreamTick,
    visual_symptoms: bool,
    orthostatic_presyncope: bool,
    sans_edema: bool,
) -> str | None:
    """Вернуть причину жёсткого RED-оверрайда или None."""
    raise NotImplementedError("SPEC 2: implement RED overrides.")


def map_status(mfi_score: float) -> TriageStatus:
    """Преобразовать MFI в GREEN/YELLOW/RED по порогам 35/60."""
    raise NotImplementedError("SPEC 2: implement status mapping.")


def compute_mfi(
    tick: StreamTick,
    baseline: PhaseBaseline,
    sleep_efficiency_pct: float,
    visual_symptoms: bool = False,
    orthostatic_presyncope: bool = False,
    sans_edema: bool = False,
) -> MfiResult:
    """Полный расчёт MFI: субшкалы -> BaseRisk -> Delta_fusion -> RED-оверрайды."""
    raise NotImplementedError("SPEC 2: implement MFI aggregation.")


def affected_systems_for(
    subscores: dict[str, float],
    tick: StreamTick,
) -> list[str]:
    """Определить затронутые системы тела для BodyTwinSVG."""
    raise NotImplementedError("SPEC 2: implement system mapping.")


def recommended_protocols_for(
    status: TriageStatus,
    active_patterns: list[str],
) -> list[str]:
    """Подобрать ID протоколов стабилизации из triage_protocols.json."""
    raise NotImplementedError("SPEC 2: implement protocol lookup.")


def build_assessment(
    tick: StreamTick,
    baseline: PhaseBaseline,
    sleep_efficiency_pct: float,
    visual_symptoms: bool = False,
    orthostatic_presyncope: bool = False,
    sans_edema: bool = False,
) -> dict[str, object]:
    """Собрать TriageAssessment, готовый к сериализации Pydantic."""
    raise NotImplementedError("SPEC 2: implement assessment assembly.")
