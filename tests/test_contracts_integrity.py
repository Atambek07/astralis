"""Структурные проверки контрактов SPEC 0.

Тест не зависит от реализации бизнес-логики: он проверяет, что Pydantic,
JSON Schema и TypeScript-зеркало не разошлись, а все 17 контрактов принимают
корректные примеры. Тестовые сообщения — на английском.
"""

from __future__ import annotations

import inspect
import json
import re
import sys
from enum import Enum
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app import schemas  # noqa: E402
from backend.app.schemas import CANONICAL_CONTRACTS  # noqa: E402

SCHEMA = json.loads((ROOT / "shared" / "contracts.schema.json").read_text(encoding="utf-8"))
TS_SOURCE = (ROOT / "frontend" / "src" / "types" / "health.ts").read_text(encoding="utf-8")

VALIDATOR = Draft202012Validator(SCHEMA)
PROVENANCE_ID = "PROV-TEST-001"


def test_schema_is_valid_draft_2020_12() -> None:
    """The shared schema must be a valid JSON Schema Draft 2020-12 document."""
    Draft202012Validator.check_schema(SCHEMA)
    assert len(SCHEMA["oneOf"]) == len(CANONICAL_CONTRACTS)


def test_python_and_json_schema_fields_match() -> None:
    """Every Pydantic model must expose exactly the JSON Schema properties."""
    for model in CANONICAL_CONTRACTS:
        definition = SCHEMA["$defs"][model.__name__]
        assert set(definition["properties"]) == set(model.model_fields), model.__name__


def _ts_interfaces() -> dict[str, set[str]]:
    """Извлечь имена полей из TypeScript-интерфейсов, включая extends."""
    blocks = re.findall(r"export interface (\w+)(?: extends (\w+))? \{(.*?)\n\}", TS_SOURCE, re.S)
    own: dict[str, set[str]] = {}
    parents: dict[str, str | None] = {}
    for name, parent, body in blocks:
        own[name] = set(re.findall(r"^\s{2}([a-z][a-z0-9_]*)\??:", body, re.M))
        parents[name] = parent
    resolved: dict[str, set[str]] = {}
    for name in own:
        fields = set(own[name])
        parent = parents[name]
        while parent:
            fields |= own.get(parent, set())
            parent = parents.get(parent)
        resolved[name] = fields
    return resolved


def test_typescript_interface_fields_match_python() -> None:
    """TypeScript interfaces must mirror every Pydantic field name exactly."""
    ts_fields = _ts_interfaces()
    for model in CANONICAL_CONTRACTS:
        assert model.__name__ in ts_fields, f"Missing TypeScript interface: {model.__name__}"
        assert ts_fields[model.__name__] == set(model.model_fields), model.__name__


def _ts_enums() -> dict[str, set[str]]:
    """Извлечь строковые union-типы TypeScript."""
    result: dict[str, set[str]] = {}
    for name, body in re.findall(r"export type (\w+) =([^;]+);", TS_SOURCE, re.S):
        values = set(re.findall(r'"([A-Za-z0-9_-]+)"', body))
        if values:
            result[name] = values
    return result


def test_typescript_enum_values_match_python() -> None:
    """TypeScript union values must match Pydantic Enum values exactly."""
    ts_enums = _ts_enums()
    python_enums = {
        name: member
        for name, member in inspect.getmembers(schemas, inspect.isclass)
        if issubclass(member, Enum) and member is not Enum
    }
    for name, enum_type in python_enums.items():
        assert name in ts_enums, f"Missing TypeScript union: {name}"
        assert ts_enums[name] == {item.value for item in enum_type}, name


def _provenance() -> dict[str, Any]:
    return {
        "provenance_id": PROVENANCE_ID,
        "source_type": "SYNTHETIC",
        "nasa_study_id": None,
        "nasa_dataset_id": None,
        "source_file": None,
        "source_url": None,
        "publication_reference": None,
        "subject_id": None,
        "collection_timepoint": None,
        "measurement_timestamp": None,
        "measurement_unit": "bpm",
        "original_value": "68.0",
        "normalized_value": 68.0,
        "processing_method": "synthetic_gaussian",
        "quality_status": "VALIDATED",
        "metric_key": "hr",
        "fallback_status": "NONE",
        "derived_from": [],
        "source_verified_utc": "2026-11-14T00:00:00Z",
        "notes": "Synthetic demo value.",
    }


def _tick() -> dict[str, Any]:
    return {
        "timestamp": "2026-05-01T08:00:00Z",
        "mission_day": 10,
        "mission_phase": "PHASE_1_ACUTE_ADAPTATION",
        "astronaut_id": "A1",
        "source_type": "SYNTHETIC",
        "hr": 68.0,
        "hrv_rmssd": 48.0,
        "spo2": 98.0,
        "systolic_bp": 118,
        "diastolic_bp": 74,
        "temp_c": 36.6,
        "resp_rate": 14.0,
        "iop_mmhg": 16.0,
        "cabin_ppco2": 2.4,
        "radiation_dose_rate": 0.012,
        "pvt_slowest10_rt": 285.0,
        "provenance_ids": [PROVENANCE_ID],
    }


def _daily() -> dict[str, Any]:
    row = _tick()
    row.update(
        {
            "sleep_duration_h": 7.4,
            "sleep_efficiency_pct": 91.8,
            "sleep_shift_active": False,
            "mood_stress_vas": 22.0,
            "pvt_mean_rt_ms": 250.0,
            "pvt_lapses_count": 1,
            "fluid_shift_index": 1.2,
            "sans_visual_symptoms": False,
            "daily_radiation_msv": 0.48,
            "cumulative_radiation_msv": 4.8,
            "ared_exercise_completed": True,
            "vo2max_ml_kg_min": 43.0,
            "respiratory_exchange_ratio": 0.95,
        }
    )
    return row


def _baseline() -> dict[str, Any]:
    return {
        "baseline_id": "BASE-A1-P1",
        "astronaut_id": "A1",
        "mission_phase": "PHASE_1_ACUTE_ADAPTATION",
        "window_start_day": 1,
        "window_end_day": 14,
        "sample_days": 14,
        "mean_hr": 68.0,
        "sd_hr": 3.2,
        "mean_hrv_rmssd": 48.0,
        "sd_hrv_rmssd": 4.1,
        "mean_pvt_slowest10_rt": 285.0,
        "sd_pvt_slowest10_rt": 14.0,
        "mean_sleep_efficiency_pct": 91.8,
        "mean_cabin_ppco2": 2.4,
        "generated_at_utc": "2026-05-01T08:00:00Z",
        "baseline_source_ids": [PROVENANCE_ID],
        "baseline_population": "Synthetic ASTRALIS demo crew (not real NASA astronauts)",
        "baseline_sample_size": 14,
        "data_completeness_pct": 100.0,
        "missing_metrics": [],
        "confidence_score": 0.95,
        "model_version": "astralis-baseline-0.2.0",
        "threshold_source": "PROJECT_SIMULATION",
        "provenance_ids": [PROVENANCE_ID],
    }


def _samples() -> dict[str, dict[str, Any]]:
    provenance = _provenance()
    tick = _tick()
    baseline = _baseline()
    daily = _daily()
    return {
        "ProvenanceRecord": provenance,
        "ProvenanceManifest": {
            "manifest_id": "MANIFEST-TEST",
            "bundle_id": "BUNDLE-TEST",
            "manifest_version": "1.0.0",
            "generated_at_utc": "2026-11-14T00:00:00Z",
            "fallback_status": "NONE",
            "records": [provenance],
        },
        "StreamTick": tick,
        "DailyTelemetryLog": daily,
        "NasaStudyRecord": {
            "study_id": "OSD-569",
            "title": "Whole Blood Measurements from the SpaceX Inspiration4 Mission",
            "description": "Metadata verified; files pending inspection.",
            "mission": "SpaceX Inspiration4",
            "verification_status": "VERIFIED_METADATA",
            "metadata_url": "https://osdr.nasa.gov/osdr/data/osd/meta/569",
            "file_index_url": "https://osdr.nasa.gov/osdr/data/osd/files/569",
            "s3_prefix": None,
            "dataset_ids": ["OSD-569-ASSAY-1"],
            "continuous_telemetry_available": None,
            "last_verified_utc": "2026-11-14T00:00:00Z",
            "notes": "No continuous telemetry is claimed until files are inspected.",
        },
        "NasaDatasetRecord": {
            "dataset_id": "OSD-569-ASSAY-1",
            "study_id": "OSD-569",
            "title": "Whole blood RNA-seq",
            "modality": "OMICS",
            "measurement_types": ["gene_expression"],
            "measurement_units": ["counts"],
            "subject_count": 4,
            "timepoint_count": 7,
            "file_count": 1,
            "access_level": "public",
            "verification_status": "VERIFIED_METADATA",
            "source_url": "https://osdr.nasa.gov/osdr/data/osd/files/569",
            "last_verified_utc": "2026-11-14T00:00:00Z",
            "continuous_telemetry": False,
            "notes": "Metadata only.",
        },
        "PhaseBaseline": baseline,
        "TriageAssessment": {
            "timestamp": "2026-05-01T08:00:00Z",
            "astronaut_id": "A1",
            "mission_phase": "PHASE_1_ACUTE_ADAPTATION",
            "mfi_risk_score": 18.0,
            "triage_status": "GREEN",
            "active_fusion_patterns": [],
            "affected_systems": [],
            "recommended_protocol_ids": [],
            "requires_eva_hold": False,
            "data_completeness_pct": 100.0,
            "missing_metrics": [],
            "confidence_score": 0.95,
            "model_version": "astralis-triage-0.2.0",
            "data_quality_status": "VALIDATED",
            "requires_human_review": False,
            "provenance_ids": [PROVENANCE_ID],
        },
        "DetectorResult": {
            "detector_id": "DET-01",
            "name": "Hypercapnic Cabin & Nocturnal Pocket",
            "triggered": False,
            "severity": "LOW",
            "confidence": 0.0,
            "clinical_summary": "Cabin CO2 is below the detector threshold.",
            "nasa_references": ["NASA-STD-3001 [V2 6004]"],
            "recommended_action": "Continue routine monitoring.",
            "threshold_source": "NASA_PUBLISHED",
            "data_completeness_pct": 100.0,
            "model_version": "astralis-detectors-0.2.0",
            "provenance_ids": [PROVENANCE_ID],
        },
        "ImpactForecast": {
            "astronaut_id": "A1",
            "generated_at_utc": "2026-05-01T08:00:00Z",
            "short_term_horizons": [
                {
                    "horizon_minutes": 5,
                    "cabin_ppco2": 2.4,
                    "hr": 68.0,
                    "hrv_rmssd": 48.0,
                    "spo2": 98.0,
                    "pvt_slowest10_rt": 285.0,
                    "mfi_risk_score": 18.0,
                    "prediction_lower_bound": {"cabin_ppco2": 2.2},
                    "prediction_upper_bound": {"cabin_ppco2": 2.6},
                    "confidence_score": 0.9,
                    "provenance_ids": [PROVENANCE_ID],
                }
            ],
            "time_to_threshold_alerts": [
                {
                    "metric": "cabin_ppco2",
                    "current_value": 2.4,
                    "target_threshold": 3.0,
                    "target_status": "YELLOW",
                    "seconds_remaining": 600,
                    "explanation": "Cabin CO2 is projected to reach the yellow threshold.",
                    "threshold_source": "NASA_PUBLISHED",
                    "threshold_already_crossed": False,
                    "velocity_per_second": 0.001,
                    "confidence_score": 0.8,
                    "prediction_lower_bound": 500.0,
                    "prediction_upper_bound": 700.0,
                    "provenance_ids": [PROVENANCE_ID],
                }
            ],
            "long_term_trajectory": [
                {
                    "horizon_days": 7,
                    "vo2max_ml_kg_min": 42.5,
                    "cumulative_radiation_msv": 8.2,
                    "radiation_budget_remaining_pct": 98.6,
                    "sans_risk_probability": 0.1,
                    "prediction_lower_bound": {"vo2max_ml_kg_min": 41.8},
                    "prediction_upper_bound": {"vo2max_ml_kg_min": 43.2},
                    "confidence_score": 0.85,
                    "provenance_ids": [PROVENANCE_ID],
                }
            ],
            "model_version": "astralis-impact-0.2.0",
            "confidence_score": 0.85,
            "is_low_confidence": False,
            "data_completeness_pct": 100.0,
            "missing_metrics": [],
            "provenance_ids": [PROVENANCE_ID],
        },
        "SbarMedicalReport": {
            "report_id": "SBAR-TEST",
            "generated_at_utc": "2026-05-01T08:00:00Z",
            "comm_delay_profile": "MARS",
            "round_trip_latency_sec": 2640,
            "situation": "Routine monitoring.",
            "background": "Synthetic demo crew.",
            "assessment": "No acute findings.",
            "recommendation": "Continue monitoring.",
            "attached_telemetry_snapshot": tick,
            "nasa_protocol_citations": ["NASA-STD-3001"],
            "model_version": "astralis-sbar-0.2.0",
            "provenance_ids": [PROVENANCE_ID],
        },
        "AstronautProfile": {
            "astronaut_id": "A1",
            "display_name": "Commander A1",
            "mission_role": "Commander",
            "age": 38,
            "sex": "FEMALE",
            "height_cm": 170.0,
            "mass_kg": 65.0,
            "mission_name": "ASTRALIS Demo Mission",
            "mission_duration_days": 180,
            "is_control": False,
            "source_type": "SYNTHETIC",
            "provenance_ids": [PROVENANCE_ID],
        },
        "AnomalyManifestEntry": {
            "anomaly_id": "ANOM-A1-01",
            "astronaut_id": "A1",
            "detector_id": "DET-01",
            "label": "Hypercapnic Cabin & Nocturnal Pocket",
            "onset_utc": "2026-05-01T08:08:00Z",
            "yellow_utc": "2026-05-01T08:11:00Z",
            "red_utc": "2026-05-01T08:15:00Z",
            "peak_utc": "2026-05-01T08:13:00Z",
            "recovery_utc": "2026-05-01T08:22:00Z",
            "affected_systems": ["RESPIRATORY_ENV", "NEURO_BEHAVIORAL"],
            "description": "Seeded synthetic hypercapnia scenario.",
            "source_type": "SYNTHETIC",
            "provenance_ids": [PROVENANCE_ID],
        },
        "NasaEvidenceCard": {
            "card_id": "CARD-001",
            "title": "Why CO2 Rises on Station",
            "body_system": "RESPIRATORY_ENV",
            "phenomenon": "Elevated cabin CO2.",
            "why_it_happens": "Closed-loop air revitalization can lag crew production.",
            "countermeasure": "Increase CDRA throughput and ventilation.",
            "nasa_report_id": "NASA-STD-3001 [V2 6004]",
            "source_url": "https://www.nasa.gov/",
            "tags": ["co2", "environment"],
            "provenance_ids": [PROVENANCE_ID],
        },
        "TriageProtocol": {
            "protocol_id": "PROT-CO2-01",
            "title": "Cabin CO2 Response",
            "severity": "HIGH",
            "trigger_condition": "Cabin ppCO2 at or above 3.0 mmHg.",
            "steps": ["Notify the crew.", "Increase ventilation.", "Reduce exertion."],
            "escalate_if": ["ppCO2 reaches 7.6 mmHg"],
            "citation": "ISS Flight Rule B17-5",
            "provenance_ids": [PROVENANCE_ID],
        },
        "MedicalGuideline": {
            "guideline_id": "GUIDE-CO2-01",
            "title": "Cabin CO2 Limits",
            "category": "Environmental",
            "summary": "Operational CO2 limits for crewed spacecraft.",
            "key_values": {"cabin_ppco2_yellow": 3.0, "cabin_ppco2_red": 7.6},
            "threshold_source": "NASA_PUBLISHED",
            "citation": "NASA-STD-3001 [V2 6004]",
            "source_url": "https://www.nasa.gov/",
            "provenance_ids": [PROVENANCE_ID],
        },
        "LaboratoryPanel": {
            "panel_id": "LAB-A1-D01",
            "astronaut_id": "A1",
            "collected_at_utc": "2026-05-01T08:00:00Z",
            "mission_day": 1,
            "panel_type": "CBC",
            "source_type": "SYNTHETIC",
            "results": {"hemoglobin_g_dl": 14.2, "wbc_k_ul": 6.1},
            "interpretation": "Within the synthetic reference range.",
            "data_completeness_pct": 100.0,
            "provenance_ids": [PROVENANCE_ID],
        },
    }


@pytest.mark.parametrize("model_name", [m.__name__ for m in CANONICAL_CONTRACTS])
def test_contract_samples_validate(model_name: str) -> None:
    """Every canonical contract must accept a representative valid document."""
    sample = _samples()[model_name]
    VALIDATOR.validate(sample)
    model = getattr(schemas, model_name)
    model.model_validate(sample)


def test_synthetic_provenance_never_claims_nasa_identity() -> None:
    """Synthetic records must use null NASA identifiers and no real subject ID."""
    record = schemas.ProvenanceRecord.model_validate(_provenance())
    assert record.source_type is schemas.SourceType.SYNTHETIC
    assert record.nasa_study_id is None
    assert record.nasa_dataset_id is None
    assert record.subject_id is None
