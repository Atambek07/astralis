"""Генератор клинического SBAR-пакета для отложенной передачи врачу.

S = Situation, B = Background, A = Assessment, R = Recommendation.
Весь текст отчёта — строго на английском (требование NASA Space Apps).
Реализация принадлежит Backend-agent (SPEC 2).
"""

from __future__ import annotations

from collections.abc import Sequence

from .schemas import (
    CommDelayProfile,
    DailyTelemetryLog,
    DetectorResult,
    PhaseBaseline,
    SbarMedicalReport,
    StreamTick,
    TriageAssessment,
)

# Односторонняя задержка в секундах: LEO 0, Луна 30, Марс 1320 (22 минуты).
COMM_ONE_WAY_LATENCY_SEC: dict[CommDelayProfile, int] = {
    CommDelayProfile.LEO: 0,
    CommDelayProfile.LUNAR: 30,
    CommDelayProfile.MARS: 1320,
}

# Полный round-trip: запрос врача + ответ экипажа.
COMM_ROUND_TRIP_LATENCY_SEC: dict[CommDelayProfile, int] = {
    profile: latency * 2 for profile, latency in COMM_ONE_WAY_LATENCY_SEC.items()
}

# Версия генератора SBAR; попадает в SbarMedicalReport.model_version.
SBAR_MODEL_VERSION: str = "astralis-sbar-0.2.0"


def build_situation(
    tick: StreamTick,
    triage: TriageAssessment,
) -> str:
    """Сформировать раздел Situation на английском."""
    raise NotImplementedError("SPEC 2: implement SBAR Situation.")


def build_background(
    tick: StreamTick,
    baseline: PhaseBaseline,
    latest_daily: DailyTelemetryLog,
    active_detectors: Sequence[DetectorResult],
) -> str:
    """Сформировать раздел Background на английском."""
    raise NotImplementedError("SPEC 2: implement SBAR Background.")


def build_assessment(
    triage: TriageAssessment,
    active_detectors: Sequence[DetectorResult],
    forecast_summary: str,
) -> str:
    """Сформировать раздел Assessment на английском."""
    raise NotImplementedError("SPEC 2: implement SBAR Assessment.")


def build_recommendation(
    triage: TriageAssessment,
    active_detectors: Sequence[DetectorResult],
    protocol_summaries: Sequence[str],
) -> str:
    """Сформировать раздел Recommendation на английском."""
    raise NotImplementedError("SPEC 2: implement SBAR Recommendation.")


def generate_sbar_report(
    tick: StreamTick,
    triage: TriageAssessment,
    baseline: PhaseBaseline,
    latest_daily: DailyTelemetryLog,
    active_detectors: Sequence[DetectorResult],
    forecast_summary: str,
    protocol_summaries: Sequence[str],
    comm_delay_profile: CommDelayProfile,
) -> SbarMedicalReport:
    """Собрать полный SBAR-отчёт с латентностью и цитатами NASA."""
    raise NotImplementedError("SPEC 2: implement SBAR assembly.")
