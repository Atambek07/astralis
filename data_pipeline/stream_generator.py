"""Генератор 60-минутного 1-Гц потока телеметрии.

A1 — основной астронавт с четырьмя заложенными аномалиями.
A2 — здоровый контроль без аномалий.
Реализация принадлежит Data-agent (SPEC 1).

Все значения в JSON и текстовых полях — на английском.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

# При прямом запуске скрипта добавляем корень репозитория в sys.path,
# чтобы импорт backend.app.schemas работал и без PYTHONPATH.
_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import ProvenanceRecord, SourceType, StreamTick

# Параметры потока.
STREAM_DURATION_MINUTES: int = 60
STREAM_FREQUENCY_HZ: int = 1
TICKS_PER_ASTRONAUT: int = STREAM_DURATION_MINUTES * 60 * STREAM_FREQUENCY_HZ  # 3600
DEFAULT_SEED: int = 20260501
STREAM_START_UTC: str = "2026-05-01T08:00:00Z"

# Экипаж демо: A1 — пациент, A2 — контроль.
# ВАЖНО: оба профиля синтетические и не являются реальными астронавтами NASA.
CREW_IDS: tuple[str, ...] = ("A1", "A2")
CREW_SOURCE_TYPE: SourceType = SourceType.SYNTHETIC
SYNTHETIC_GENERATOR_VERSION: str = "astralis-stream-0.2.0"
SYNTHETIC_STUDY_ID: str | None = None
SYNTHETIC_DATASET_ID: str | None = None
SYNTHETIC_SUBJECT_PREFIX: str = "SYNTH"

# Четыре аномалии A1 внутри 60-минутного окна (минуты от старта).
# Точные метки onset/yellow/red/peak/recovery фиксирует anomaly_manifest.json.
A1_ANOMALY_WINDOWS: tuple[dict[str, object], ...] = (
    {
        "anomaly_id": "ANOM-A1-01",
        "detector_id": "DET-01",
        "label": "Hypercapnic Cabin & Nocturnal Pocket",
        "start_minute": 8,
        "end_minute": 18,
        "target_systems": ["RESPIRATORY_ENV", "NEURO_BEHAVIORAL"],
    },
    {
        "anomaly_id": "ANOM-A1-02",
        "detector_id": "DET-03",
        "label": "SANS Neuro-Ocular & Cephalad Fluid Shift",
        "start_minute": 22,
        "end_minute": 32,
        "target_systems": ["NEURO_OCULAR_SANS"],
    },
    {
        "anomaly_id": "ANOM-A1-03",
        "detector_id": "DET-05",
        "label": "Circadian Slam-Shift & Hypnotic Residual",
        "start_minute": 36,
        "end_minute": 46,
        "target_systems": ["NEURO_BEHAVIORAL", "ENDOCRINE_METABOLIC"],
    },
    {
        "anomaly_id": "ANOM-A1-04",
        "detector_id": "DET-06",
        "label": "SPE Acute Radiation & GCR Biological Impact",
        "start_minute": 48,
        "end_minute": 56,
        "target_systems": ["IMMUNE_MUSCULOSKELETAL", "ENDOCRINE_METABOLIC"],
    },
)

# Полная конфигурация генерации сохраняется рядом с бандлом.
GENERATION_CONFIG_PATH: str = "data_bundle/synthetic/generation_config.json"
GENERATION_CONFIG: dict[str, object] = {
    "generator_version": SYNTHETIC_GENERATOR_VERSION,
    "seed": DEFAULT_SEED,
    "duration_minutes": STREAM_DURATION_MINUTES,
    "frequency_hz": STREAM_FREQUENCY_HZ,
    "ticks_per_astronaut": TICKS_PER_ASTRONAUT,
    "start_utc": STREAM_START_UTC,
    "mission_day": 10,
    "mission_phase": "PHASE_1_ACUTE_ADAPTATION",
    "crew_ids": list(CREW_IDS),
    "anomaly_windows": list(A1_ANOMALY_WINDOWS),
    "source_type": CREW_SOURCE_TYPE.value,
    "study_id": SYNTHETIC_STUDY_ID,
    "notes": "Synthetic demo crew; not real NASA astronauts.",
}

# Базовые значения здорового астронавта (Phase 1, день 10).
HEALTHY_BASELINE: dict[str, float] = {
    "hr": 68.0,
    "hrv_rmssd": 48.0,
    "spo2": 98.0,
    "systolic_bp": 118.0,
    "diastolic_bp": 74.0,
    "temp_c": 36.6,
    "resp_rate": 14.0,
    "cabin_ppco2": 2.4,
    "radiation_dose_rate": 0.012,
    "iop_mmhg": 16.0,
    "pvt_slowest10_rt": 285.0,
}


def generate_stream(
    astronaut_id: str,
    seed: int = DEFAULT_SEED,
    with_anomalies: bool = True,
    start_utc: str = STREAM_START_UTC,
    provenance_ids: list[str] | None = None,
) -> list[StreamTick]:
    """Сгенерировать 3 600 синтетических тиков для одного астронавта.

    A1 получает четыре аномалии из A1_ANOMALY_WINDOWS, A2 остаётся контролем.
    Каждый тик обязан содержать provenance_ids с SourceType.SYNTHETIC.
    """
    raise NotImplementedError("SPEC 1: implement 1-Hz stream generator.")


def build_synthetic_provenance_records() -> list[ProvenanceRecord]:
    """Создать provenance-записи SYNTHETIC с seed и generation_config."""
    raise NotImplementedError("SPEC 1: implement synthetic provenance records.")


def write_generation_config(destination: Path) -> Path:
    """Сохранить seed, версию генератора и полную конфигурацию сценария."""
    raise NotImplementedError("SPEC 1: implement generation config export.")


def write_jsonl(ticks: Sequence[StreamTick], output_path: Path) -> int:
    """Записать тики в JSONL и вернуть их количество."""
    raise NotImplementedError("SPEC 1: implement JSONL writer.")


def main() -> None:
    """CLI: python data_pipeline/stream_generator.py."""
    raise NotImplementedError("SPEC 1: implement CLI entrypoint.")


if __name__ == "__main__":
    main()
