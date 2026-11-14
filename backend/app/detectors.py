"""Семь специализированных детекторов аномалий NASA (DET-01 .. DET-07).

Реализация принадлежит Backend-agent (SPEC 2).
Каталог и пороги зафиксированы Architect-агентом; изменения — только через AGENTS.md.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .schemas import (
    BodySystemId,
    DailyTelemetryLog,
    DetectorId,
    DetectorResult,
    DetectorSeverity,
    PhaseBaseline,
    StreamTick,
    ThresholdSource,
)

# Версия каталога и порогов детекторов.
MODEL_VERSION: str = "astralis-detectors-0.2.0"

# Происхождение порогов по детекторам; уточняется в AGENTS.md.
DETECTOR_THRESHOLD_SOURCES: dict[DetectorId, ThresholdSource] = {
    DetectorId.DET_01: ThresholdSource.NASA_PUBLISHED,
    DetectorId.DET_02: ThresholdSource.RESEARCH_REFERENCE,
    DetectorId.DET_03: ThresholdSource.RESEARCH_REFERENCE,
    DetectorId.DET_04: ThresholdSource.RESEARCH_REFERENCE,
    DetectorId.DET_05: ThresholdSource.RESEARCH_REFERENCE,
    DetectorId.DET_06: ThresholdSource.NASA_PUBLISHED,
    DetectorId.DET_07: ThresholdSource.NASA_PUBLISHED,
}

# ---------------------------------------------------------------------------
# Пороговые константы детекторов (locked)
# ---------------------------------------------------------------------------

DET01_CO2_THRESHOLD_MMHG: float = 3.0
DET01_NOCTURNAL_THRESHOLD_MMHG: float = 3.5
DET01_SUSTAINED_SECONDS: int = 300
DET01_HIGH_MMHG: float = 5.5
DET01_CRITICAL_MMHG: float = 7.6      # ISS Flight Rule B17-5

DET02_CO2_MMHG: float = 3.0
DET02_PVT_DELTA_MS: float = 45.0
DET02_HRV_DELTA_MS: float = -6.0

DET03_IOP_THRESHOLD_MMHG: float = 21.0
DET03_IOP_SEVERE_MMHG: float = 25.0
DET03_FLUID_SHIFT_THRESHOLD: float = 1.5

DET04_ORTHOSTATIC_WINDOW_SEC: int = 180
DET04_SBP_DROP_MMHG: float = 20.0
DET04_HR_RISE_BPM: float = 30.0

DET05_SLEEP_EFFICIENCY_THRESHOLD_PCT: float = 89.2   # zsac006: 91.8 vs 89.2
DET05_SLEEP_DURATION_THRESHOLD_H: float = 6.0
DET05_PVT_LAPSES_THRESHOLD: int = 3

DET06_ACUTE_DOSE_RATE_MSV_H: float = 1.0
DET06_CUMULATIVE_BUDGET_FRACTION: float = 0.80
DET06_DAILY_ALERT_MSV: float = 2.0

DET07_VO2MAX_MINIMUM: float = 36.5
DET07_RQ_THRESHOLD: float = 0.92
DET07_MISSED_ARED_DAYS: int = 3


@dataclass(frozen=True)
class DetectorDefinition:
    """Статическое описание детектора для UI и документации."""

    detector_id: DetectorId
    name: str
    primary_systems: tuple[BodySystemId, ...]
    nasa_references: tuple[str, ...]
    threshold_source: ThresholdSource = ThresholdSource.NASA_PUBLISHED


# Каталог должен совпадать с таблицей DET-01..DET-07 в AGENTS.md.
DETECTOR_CATALOG: tuple[DetectorDefinition, ...] = (
    DetectorDefinition(
        detector_id=DetectorId.DET_01,
        name="Hypercapnic Cabin & Nocturnal Pocket",
        primary_systems=(BodySystemId.RESPIRATORY_ENV, BodySystemId.NEURO_BEHAVIORAL),
        nasa_references=(
            "NASA-STD-3001 [V2 6004]",
            "OCHMO-TB-004",
            "WEAR Lab PCO2M",
            "ISS Flight Rule B17-5",
        ),
    ),
    DetectorDefinition(
        detector_id=DetectorId.DET_02,
        name="Multi-Signal Hypercapnic Neurocognitive Triad",
        primary_systems=(
            BodySystemId.NEURO_BEHAVIORAL,
            BodySystemId.CARDIOVASCULAR,
            BodySystemId.RESPIRATORY_ENV,
        ),
        nasa_references=(
            "NASA TechPort #23201",
            "PVT-B",
            "SPACECOT",
            "ISS operational CO2 discrepancy",
        ),
        threshold_source=ThresholdSource.RESEARCH_REFERENCE,
    ),
    DetectorDefinition(
        detector_id=DetectorId.DET_03,
        name="SANS Neuro-Ocular & Cephalad Fluid Shift",
        primary_systems=(BodySystemId.NEURO_OCULAR_SANS,),
        nasa_references=(
            "NASA HRP SANS Risk",
            "OSDR OSD-815",
            "OSDR OSD-816",
            "OSDR OSD-817",
            "OSDR OSD-818",
        ),
        threshold_source=ThresholdSource.RESEARCH_REFERENCE,
    ),
    DetectorDefinition(
        detector_id=DetectorId.DET_04,
        name="Orthostatic Intolerance & Autonomic Recovery",
        primary_systems=(BodySystemId.CARDIOVASCULAR, BodySystemId.NEURO_BEHAVIORAL),
        nasa_references=(
            "NLSP DSO 463",
            "NLSP DSO 602",
            "Cardiocog-2",
            "PMC420472",
            "R+30 HRV recovery",
        ),
        threshold_source=ThresholdSource.RESEARCH_REFERENCE,
    ),
    DetectorDefinition(
        detector_id=DetectorId.DET_05,
        name="Circadian Slam-Shift & Hypnotic Residual",
        primary_systems=(BodySystemId.NEURO_BEHAVIORAL, BodySystemId.ENDOCRINE_METABOLIC),
        nasa_references=(
            "NLSP RST",
            "SLEEP zsac006",
            "PMC7515915",
        ),
        threshold_source=ThresholdSource.RESEARCH_REFERENCE,
    ),
    DetectorDefinition(
        detector_id=DetectorId.DET_06,
        name="SPE Acute Radiation & GCR Biological Impact",
        primary_systems=(
            BodySystemId.IMMUNE_MUSCULOSKELETAL,
            BodySystemId.ENDOCRINE_METABOLIC,
        ),
        nasa_references=(
            "NASA-STD-3001 [V1 4029]",
            "OSDR OSD-977 BioSentinel",
            "OSDR OSD-968",
            "OSDR OSD-898",
            "OSDR OSD-989",
        ),
    ),
    DetectorDefinition(
        detector_id=DetectorId.DET_07,
        name="Cardiorespiratory Deconditioning & Metabolic RQ Countermeasure",
        primary_systems=(
            BodySystemId.CARDIOVASCULAR,
            BodySystemId.IMMUNE_MUSCULOSKELETAL,
            BodySystemId.ENDOCRINE_METABOLIC,
        ),
        nasa_references=(
            "NASA-STD-3001 [V1 4017-4020]",
            "ARED",
            "Metabolic RQ",
        ),
    ),
)


def detect_01_hypercapnic_cabin(
    tick: StreamTick,
    history: Sequence[StreamTick],
    daily: DailyTelemetryLog | None,
) -> DetectorResult:
    """DET-01: устойчивая гиперкапния кабины или ночной CO2-карман."""
    raise NotImplementedError("SPEC 2: implement DET-01.")


def detect_02_hypercapnic_neurocognitive_triad(
    tick: StreamTick,
    baseline: PhaseBaseline,
) -> DetectorResult:
    """DET-02: CO2 + замедление PVT-B + падение HRV одновременно."""
    raise NotImplementedError("SPEC 2: implement DET-02.")


def detect_03_sans(
    tick: StreamTick,
    daily: DailyTelemetryLog | None,
) -> DetectorResult:
    """DET-03: SANS — рост ВГД, флюидный сдвиг, зрительные симптомы."""
    raise NotImplementedError("SPEC 2: implement DET-03.")


def detect_04_orthostatic_intolerance(
    tick: StreamTick,
    history: Sequence[StreamTick],
    baseline: PhaseBaseline,
) -> DetectorResult:
    """DET-04: ортостатическая непереносимость и замедленное восстановление HRV."""
    raise NotImplementedError("SPEC 2: implement DET-04.")


def detect_05_circadian_slam_shift(
    tick: StreamTick,
    daily: DailyTelemetryLog | None,
) -> DetectorResult:
    """DET-05: слэм-сдвиг циркадного ритма и остаточная седация гипнотиком."""
    raise NotImplementedError("SPEC 2: implement DET-05.")


def detect_06_radiation(
    tick: StreamTick,
    daily: DailyTelemetryLog | None,
) -> DetectorResult:
    """DET-06: острая SPE-доза или приближение к радиационному бюджету."""
    raise NotImplementedError("SPEC 2: implement DET-06.")


def detect_07_deconditioning(
    tick: StreamTick,
    daily: DailyTelemetryLog | None,
) -> DetectorResult:
    """DET-07: детренированность, пропуск ARED и метаболический RQ < 0.92."""
    raise NotImplementedError("SPEC 2: implement DET-07.")


def run_all_detectors(
    tick: StreamTick,
    baseline: PhaseBaseline,
    history: Sequence[StreamTick],
    daily: DailyTelemetryLog | None,
) -> list[DetectorResult]:
    """Запустить DET-01 .. DET-07 и вернуть результаты в порядке ID."""
    raise NotImplementedError("SPEC 2: implement detector orchestration.")
