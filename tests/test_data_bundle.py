"""Проверки целостности офлайн-бандла (SPEC 1).

Владелец: Data-agent. Тесты запускаются после `make data`.
Все сообщения и описания assert — на английском.
"""

from __future__ import annotations

import json
import math
import sqlite3
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "data_bundle"
FRONTEND_DATA = ROOT / "frontend" / "public" / "data"

REQUIRED_TABLES = {
    "astronaut_profiles",
    "daily_telemetry",
    "stream_ticks",
    "events",
    "protocols",
    "baselines",
    "study_catalog",
    "dataset_catalog",
    "provenance_records",
    "synthetic_config",
}

REQUIRED_STUDIES = {
    "OSD-569",
    "OSD-570",
    "OSD-571",
    "OSD-572",
    "OSD-573",
    "OSD-575",
    "OSD-656",
}


def _load_json(path: Path) -> Any:
    """Прочитать JSON-артефакт."""
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    """Прочитать JSONL и вернуть список объектов."""
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _iso_utc(value: str) -> datetime:
    """Разобрать ISO-8601 UTC timestamp."""
    assert value.endswith("Z"), f"Timestamp must use UTC Z suffix: {value}"
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _mfi(
    tick: dict[str, Any],
    baseline: dict[str, Any],
    daily_by_key: dict[tuple[str, int], dict[str, Any]],
) -> float:
    """Локальная MFI-проверка без импорта бэкенд-движка."""
    hr = tick["hr"]
    hrv = tick["hrv_rmssd"]
    pvt = tick["pvt_slowest10_rt"]
    day = tick["mission_day"]
    daily = daily_by_key[(tick["astronaut_id"], day)]
    sleep = daily["sleep_efficiency_pct"]

    s_hr = min(3.0, abs(hr - baseline["mean_hr"]) / 4.0)
    s_hrv = min(3.0, max(0.0, (baseline["mean_hrv_rmssd"] - hrv) / 6.0))
    s_pvt = min(3.0, max(0.0, (pvt - baseline["mean_pvt_slowest10_rt"]) / 45.0))
    s_sleep = min(3.0, max(0.0, (91.8 - sleep) / 2.0))
    s_co2 = min(3.0, max(0.0, (tick["cabin_ppco2"] - 2.5) / 1.5))

    base = (100.0 / 3.0) * (
        0.15 * s_hr + 0.20 * s_hrv + 0.25 * s_pvt + 0.15 * s_sleep + 0.25 * s_co2
    )
    fusion = 0.0
    if tick["cabin_ppco2"] > 3.0 and s_pvt >= 1.0 and s_hrv >= 1.0:
        fusion += 15.0
    if tick["cabin_ppco2"] > 3.0 and (
        tick["iop_mmhg"] >= 21.0 or daily["sans_visual_symptoms"]
    ):
        fusion += 10.0
    return min(100.0, base + fusion)


def test_bundle_artifacts_exist_and_parse() -> None:
    """All required bundle artifacts must exist and parse as UTF-8 JSON/JSONL."""
    required = [
        BUNDLE / "telemetry_stream_60m.jsonl",
        BUNDLE / "telemetry_180d.json",
        BUNDLE / "nasa_baselines.json",
        BUNDLE / "astronaut_profiles.json",
        BUNDLE / "astronaut_health.db",
        BUNDLE / "bundle_manifest.json",
        BUNDLE / "synthetic" / "anomaly_manifest.json",
        BUNDLE / "synthetic" / "generation_config.json",
        BUNDLE / "clinical" / "nasa_medical_guidelines.json",
        BUNDLE / "clinical" / "triage_protocols.json",
        BUNDLE / "clinical" / "nasa_evidence_cards.json",
        BUNDLE / "clinical" / "laboratory_panels_seed.json",
        BUNDLE / "processed" / "nasa_laboratory_results.json",
        BUNDLE / "processed" / "microbiome_diversity.json",
        BUNDLE / "provenance" / "provenance_manifest.json",
        BUNDLE / "provenance" / "study_catalog.json",
        BUNDLE / "provenance" / "dataset_registry.json",
        BUNDLE / "manifests" / "download_manifest.json",
        BUNDLE / "manifests" / "ingestion_report.json",
        BUNDLE / "manifests" / "data_quality_report.json",
    ]
    for path in required:
        assert path.exists(), f"Missing bundle artifact: {path}"
        if path.suffix in {".json", ".jsonl"}:
            if path.suffix == ".jsonl":
                _load_jsonl(path)
            else:
                _load_json(path)


def test_stream_has_3600_ticks_per_astronaut_at_1hz() -> None:
    """The stream must contain exactly 3,600 contiguous 1 Hz ticks per astronaut."""
    rows = _load_jsonl(BUNDLE / "telemetry_stream_60m.jsonl")
    assert len(rows) == 7200, f"Expected 7,200 ticks, found {len(rows)}"
    by_astronaut: dict[str, list[dict[str, Any]]] = {"A1": [], "A2": []}
    for row in rows:
        assert row["source_type"] == "SYNTHETIC"
        assert row["astronaut_id"] in by_astronaut
        assert row["provenance_ids"], "Each tick must carry provenance"
        by_astronaut[row["astronaut_id"]].append(row)
    for astronaut_id, ticks in by_astronaut.items():
        assert len(ticks) == 3600, f"{astronaut_id} must have 3,600 ticks"
        ticks.sort(key=lambda row: row["timestamp"])
        parsed = [_iso_utc(row["timestamp"]) for row in ticks]
        assert parsed[0] == datetime(2026, 5, 1, 8, 0, 0, tzinfo=timezone.utc)
        assert parsed[-1] == datetime(2026, 5, 1, 8, 59, 59, tzinfo=timezone.utc)
        for left, right in zip(parsed, parsed[1:]):
            assert right - left == timedelta(seconds=1)
        assert all(row["mission_day"] == 10 for row in ticks)
        assert all(row["mission_phase"] == "PHASE_1_ACUTE_ADAPTATION" for row in ticks)


def test_all_json_artifacts_validate_against_contracts_schema() -> None:
    """Every list artifact must validate against the shared JSON Schema."""
    schema = _load_json(ROOT / "shared" / "contracts.schema.json")
    defs = schema.get("$defs", {})
    mapping = [
        (BUNDLE / "astronaut_profiles.json", "AstronautProfile"),
        (BUNDLE / "telemetry_180d.json", "DailyTelemetryLog"),
        (BUNDLE / "nasa_baselines.json", "PhaseBaseline"),
        (BUNDLE / "synthetic" / "anomaly_manifest.json", "AnomalyManifestEntry"),
        (BUNDLE / "clinical" / "nasa_medical_guidelines.json", "MedicalGuideline"),
        (BUNDLE / "clinical" / "triage_protocols.json", "TriageProtocol"),
        (BUNDLE / "clinical" / "nasa_evidence_cards.json", "NasaEvidenceCard"),
        (BUNDLE / "clinical" / "laboratory_panels_seed.json", "LaboratoryPanel"),
        (BUNDLE / "provenance" / "study_catalog.json", "NasaStudyRecord"),
        (BUNDLE / "provenance" / "dataset_registry.json", "NasaDatasetRecord"),
    ]
    for path, definition in mapping:
        rows = _load_json(path)
        assert isinstance(rows, list), f"{path} must contain a list"
        validator = Draft202012Validator({"$ref": f"#/$defs/{definition}", "$defs": defs})
        errors: list[str] = []
        for index, row in enumerate(rows):
            for error in validator.iter_errors(row):
                errors.append(f"{path.name}[{index}]: {error.message}")
        assert not errors, f"{path} failed schema validation: {errors[:5]}"
    manifest = _load_json(BUNDLE / "provenance" / "provenance_manifest.json")
    validator = Draft202012Validator({"$ref": "#/$defs/ProvenanceManifest", "$defs": defs})
    errors = [error.message for error in validator.iter_errors(manifest)]
    assert not errors, f"Provenance manifest failed validation: {errors[:5]}"
    lab = _load_json(BUNDLE / "processed" / "nasa_laboratory_results.json")
    validator = Draft202012Validator({"$ref": "#/$defs/LaboratoryResult", "$defs": defs})
    lab_errors: list[str] = []
    for index, row in enumerate(lab.get("records", [])):
        for error in validator.iter_errors(row):
            lab_errors.append(f"lab[{index}]: {error.message}")
    assert not lab_errors, f"Real laboratory results failed validation: {lab_errors[:5]}"
    stream = _load_jsonl(BUNDLE / "telemetry_stream_60m.jsonl")
    validator = Draft202012Validator({"$ref": "#/$defs/StreamTick", "$defs": defs})
    stream_errors: list[str] = []
    for index, row in enumerate(stream):
        for error in validator.iter_errors(row):
            stream_errors.append(f"stream[{index}]: {error.message}")
    assert not stream_errors, f"Stream ticks failed validation: {stream_errors[:5]}"


def test_sqlite_integrity_required_tables_and_counts() -> None:
    """SQLite must pass integrity_check, contain required tables, and correct row counts."""
    connection = sqlite3.connect(BUNDLE / "astronaut_health.db")
    try:
        integrity = connection.execute("PRAGMA integrity_check").fetchone()
        assert integrity and integrity[0] == "ok", "PRAGMA integrity_check failed"
        tables = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        missing = REQUIRED_TABLES - tables
        assert not missing, f"Missing SQLite tables: {missing}"
        counts = {
            "astronaut_profiles": 2,
            "daily_telemetry": 360,
            "stream_ticks": 7200,
            "events": 4,
            "baselines": 4,
            "protocols": 8,
            "study_catalog": 70,
            "dataset_catalog": 59,
        }
        for table, expected in counts.items():
            actual = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            assert actual >= expected, f"{table} has {actual} rows, expected >= {expected}"
        indexes = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type='index'")
        }
        for index in (
            "idx_daily_astronaut",
            "idx_daily_day",
            "idx_daily_astronaut_day",
            "idx_stream_astronaut",
            "idx_stream_day",
            "idx_stream_astronaut_day",
        ):
            assert index in indexes, f"Missing SQLite index: {index}"
    finally:
        connection.close()


def test_anomaly_manifest_matches_stream_timestamps_and_thresholds() -> None:
    """Manifest timestamps must exist and A1 must reach YELLOW and RED thresholds."""
    stream = _load_jsonl(BUNDLE / "telemetry_stream_60m.jsonl")
    by_id = {row["astronaut_id"]: row for row in stream}
    stream_by_id = {
        astronaut_id: sorted(
            [row for row in stream if row["astronaut_id"] == astronaut_id],
            key=lambda row: row["timestamp"],
        )
        for astronaut_id in ("A1", "A2")
    }
    daily = _load_json(BUNDLE / "telemetry_180d.json")
    daily_by_key = {(row["astronaut_id"], row["mission_day"]): row for row in daily}
    baselines = {
        row["baseline_id"]: row for row in _load_json(BUNDLE / "nasa_baselines.json")
    }
    a1_phase1 = baselines["BASE-A1-P1"]
    a2_phase1 = baselines["BASE-A2-P1"]

    anomalies = _load_json(BUNDLE / "synthetic" / "anomaly_manifest.json")
    assert len(anomalies) == 4
    assert {row["anomaly_id"] for row in anomalies} == {
        "ANOM-A1-01",
        "ANOM-A1-02",
        "ANOM-A1-03",
        "ANOM-A1-04",
    }
    for entry in anomalies:
        assert entry["astronaut_id"] == "A1"
        assert entry["source_type"] == "SYNTHETIC"
        assert entry["provenance_ids"]
        for field in ("onset_utc", "yellow_utc", "red_utc", "peak_utc", "recovery_utc"):
            timestamp = entry[field]
            matching = [row for row in stream_by_id["A1"] if row["timestamp"] == timestamp]
            assert matching, f"{entry['anomaly_id']} timestamp missing from stream: {field}"

    # Anomaly 1: MFI crosses YELLOW no later than minute 11 and RED no later than minute 15.
    a1_ticks = stream_by_id["A1"]
    start = _iso_utc(a1_ticks[0]["timestamp"])
    mfis = {
        row["timestamp"]: _mfi(row, a1_phase1, daily_by_key)
        for row in a1_ticks
    }
    yellow_deadline = (start + timedelta(minutes=11)).isoformat().replace("+00:00", "Z")
    red_deadline = (start + timedelta(minutes=15)).isoformat().replace("+00:00", "Z")
    assert any(value >= 35 for timestamp, value in mfis.items() if timestamp <= yellow_deadline)
    assert any(value >= 60 for timestamp, value in mfis.items() if timestamp <= red_deadline)

    # Anomaly 4: the hard radiation override must activate within 60 seconds of onset.
    onset4 = next(row for row in anomalies if row["anomaly_id"] == "ANOM-A1-04")["onset_utc"]
    onset_dt = _iso_utc(onset4)
    within_60s = [
        row
        for row in a1_ticks
        if onset_dt <= _iso_utc(row["timestamp"]) <= onset_dt + timedelta(seconds=60)
    ]
    assert any(row["radiation_dose_rate"] >= 1.0 for row in within_60s)

    # A2 must stay below the YELLOW MFI threshold for the whole stream.
    for row in stream_by_id["A2"]:
        assert _mfi(row, a2_phase1, daily_by_key) < 35, f"A2 exceeded GREEN at {row['timestamp']}"


def test_anomalies_return_to_baseline_within_four_minutes() -> None:
    """After recovery each anomaly metric must return close to its A1 baseline."""
    stream = _load_jsonl(BUNDLE / "telemetry_stream_60m.jsonl")
    a1 = sorted((row for row in stream if row["astronaut_id"] == "A1"), key=lambda row: row["timestamp"])
    anomalies = _load_json(BUNDLE / "synthetic" / "anomaly_manifest.json")
    metric_fields = {
        "ANOM-A1-01": ("cabin_ppco2", "pvt_slowest10_rt", "hrv_rmssd", "hr"),
        "ANOM-A1-02": ("iop_mmhg",),
        "ANOM-A1-03": ("pvt_slowest10_rt", "hrv_rmssd", "hr"),
        "ANOM-A1-04": ("radiation_dose_rate",),
    }
    for entry in anomalies:
        recovery = _iso_utc(entry["recovery_utc"])
        end = recovery + timedelta(minutes=4)
        tail = [
            row
            for row in a1
            if recovery <= _iso_utc(row["timestamp"]) <= end
        ]
        assert tail, f"No recovery ticks found for {entry['anomaly_id']}"
        for metric in metric_fields[entry["anomaly_id"]]:
            values = [row[metric] for row in tail]
            if metric == "radiation_dose_rate":
                assert max(values) < 0.10, f"Radiation did not return to baseline after {entry['anomaly_id']}"
            elif metric == "cabin_ppco2":
                assert max(values) < 3.0, f"CO2 did not return to baseline after {entry['anomaly_id']}"
            elif metric == "hrv_rmssd":
                assert min(values) > 40.0, f"HRV did not return to baseline after {entry['anomaly_id']}"
            elif metric == "hr":
                assert max(values) < 76.0, f"HR did not return to baseline after {entry['anomaly_id']}"
            elif metric == "pvt_slowest10_rt":
                assert max(values) < 330.0, f"PVT did not return to baseline after {entry['anomaly_id']}"
            elif metric == "iop_mmhg":
                assert max(values) < 21.0, f"IOP did not return to baseline after {entry['anomaly_id']}"


def test_daily_series_phase_transition_and_adherence() -> None:
    """Daily records must contain 180 days per astronaut with the locked phase split."""
    daily = _load_json(BUNDLE / "telemetry_180d.json")
    assert len(daily) == 360
    by_astronaut: dict[str, list[dict[str, Any]]] = {"A1": [], "A2": []}
    for row in daily:
        assert row["source_type"] == "SYNTHETIC"
        assert row["provenance_ids"]
        assert 1 <= row["mission_day"] <= 180
        expected_phase = "PHASE_1_ACUTE_ADAPTATION" if row["mission_day"] <= 14 else "PHASE_2_LONG_DURATION"
        assert row["mission_phase"] == expected_phase
        by_astronaut[row["astronaut_id"]].append(row)
    for astronaut_id, rows in by_astronaut.items():
        assert len(rows) == 180, f"{astronaut_id} must have 180 daily records"
        assert [row["mission_day"] for row in rows] == list(range(1, 181))
    a1_phase2 = [row for row in by_astronaut["A1"] if row["mission_day"] > 14]
    a2_phase2 = [row for row in by_astronaut["A2"] if row["mission_day"] > 14]
    a1_adherence = sum(1 for row in a1_phase2 if row["ared_exercise_completed"]) / len(a1_phase2)
    a2_adherence = sum(1 for row in a2_phase2 if row["ared_exercise_completed"]) / len(a2_phase2)
    assert a1_adherence < a2_adherence, "A1 must have lower Phase 2 ARED adherence than A2"
    assert any(row["respiratory_exchange_ratio"] < 0.92 for row in a1_phase2)
    assert any(row["daily_radiation_msv"] > 2.0 for row in daily), "Expected a synthetic SPE day"


def test_baselines_are_computed_from_daily_records() -> None:
    """Baselines must have locked phase windows and explicit validation metadata."""
    daily = _load_json(BUNDLE / "telemetry_180d.json")
    baselines = _load_json(BUNDLE / "nasa_baselines.json")
    assert len(baselines) == 4
    expected_days = {"BASE-A1-P1": 14, "BASE-A1-P2": 166, "BASE-A2-P1": 14, "BASE-A2-P2": 166}
    for baseline in baselines:
        baseline_id = baseline["baseline_id"]
        assert baseline["sample_days"] == expected_days[baseline_id]
        assert baseline["baseline_sample_size"] == expected_days[baseline_id]
        assert baseline["data_completeness_pct"] >= 70
        assert baseline["confidence_score"] >= 0.60
        assert baseline["threshold_source"] == "PROJECT_SIMULATION"
        assert baseline["baseline_source_ids"]
        assert baseline["baseline_population"]
        assert baseline["model_version"]
        assert baseline["provenance_ids"]
        astronaut_id = baseline["astronaut_id"]
        phase = baseline["mission_phase"]
        start = baseline["window_start_day"]
        end = baseline["window_end_day"]
        rows = [
            row
            for row in daily
            if row["astronaut_id"] == astronaut_id
            and row["mission_phase"] == phase
            and start <= row["mission_day"] <= end
        ]
        assert len(rows) == baseline["sample_days"]
        means = {
            "hr": baseline["mean_hr"],
            "hrv_rmssd": baseline["mean_hrv_rmssd"],
            "pvt_slowest10_rt": baseline["mean_pvt_slowest10_rt"],
            "sleep_efficiency_pct": baseline["mean_sleep_efficiency_pct"],
            "cabin_ppco2": baseline["mean_cabin_ppco2"],
        }
        for metric, expected in means.items():
            values = [row[metric] for row in rows]
            mean = sum(values) / len(values)
            assert math.isclose(mean, expected, abs_tol=0.01), (
                f"{baseline_id} {metric} does not match daily data: {mean} vs {expected}"
            )


def test_study_catalog_contains_required_and_rejected_studies() -> None:
    """The catalog must include all seven verified studies and explicit rejections."""
    studies = _load_json(BUNDLE / "provenance" / "study_catalog.json")
    by_id = {row["study_id"]: row for row in studies}
    missing = REQUIRED_STUDIES - set(by_id)
    assert not missing, f"Missing required studies: {missing}"
    for study_id in REQUIRED_STUDIES:
        row = by_id[study_id]
        assert row["verification_status"] == "VERIFIED_METADATA"
        assert row["continuous_telemetry_available"] is None
        assert row["relevance_score"] is not None
        assert row["study_category"]
        assert row["source_url"]
    rejected = [row for row in studies if row["ingestion_status"] == "REJECTED"]
    assert rejected, "At least some discovered studies must be recorded with rejection reasons"
    assert all(row["rejection_reason"] for row in rejected)
    assert all(row["notes"] for row in rejected)


def test_real_laboratory_and_microbiome_evidence_exist() -> None:
    """Processed NASA real data must contain lab values and derived microbiome diversity."""
    lab = _load_json(BUNDLE / "processed" / "nasa_laboratory_results.json")
    records = lab["records"]
    assert lab["source_type"] == "NASA_REAL"
    assert len(records) > 1000, f"Unexpectedly few real lab records: {len(records)}"
    studies = {row["source_study_id"] for row in records}
    assert {"OSD-569", "OSD-575", "OSD-656"} <= studies
    assert all(row["provenance_id"] for row in records)
    assert all(row["source_study_id"] for row in records)
    assert any(row["quality_status"] == "VALID" for row in records)
    timepoints = {row["collection_timepoint"] for row in records if row["collection_timepoint"]}
    assert {"L-92", "R+1", "R+194"} <= timepoints

    real_panels = _load_json(BUNDLE / "processed" / "nasa_laboratory_panels.json")
    assert len(real_panels) > 100, f"Too few real laboratory panels: {len(real_panels)}"
    assert all(row["source_type"] == "NASA_REAL" for row in real_panels)
    assert all(row["absolute_collection_timestamp_utc"] is None for row in real_panels)
    assert all(row["results"] for row in real_panels)
    assert all(row["provenance_ids"] for row in real_panels)

    microbiome = _load_json(BUNDLE / "processed" / "microbiome_diversity.json")
    valid = [row for row in microbiome if row["shannon_diversity"] is not None]
    assert len(valid) > 100, f"Too few valid microbiome samples: {len(valid)}"
    assert all(row["source_type"] == "NASA_DERIVED" for row in valid)
    assert all(row["provenance_id"] for row in valid)
    assert any(row["subject_id"] for row in valid)


def test_provenance_manifest_covers_all_source_classes() -> None:
    """The provenance manifest must contain real, derived, and synthetic records."""
    manifest = _load_json(BUNDLE / "provenance" / "provenance_manifest.json")
    records = manifest["records"]
    assert len(records) > 20000, f"Unexpectedly few provenance records: {len(records)}"
    types = Counter(row["source_type"] for row in records)
    assert types["NASA_REAL"] > 0
    assert types["NASA_DERIVED"] > 0
    assert types["SYNTHETIC"] > 0
    for record in records:
        assert record["provenance_id"]
        assert record["processing_method"]
        assert record["quality_status"]
        assert record["fallback_status"] in {"NONE", "CACHE_FALLBACK", "SYNTHETIC_FALLBACK", "UNAVAILABLE"}
        if record["source_type"] == "SYNTHETIC":
            assert record["nasa_study_id"] is None
            assert record["subject_id"] is None
            assert record["generator_name"]
            assert record["generator_version"]
            assert record["scenario_id"]
            assert record["random_seed"] is not None
        else:
            assert record["nasa_study_id"] or record["nasa_dataset_id"]
            assert record["notes"]


def test_knowledge_artifacts_meet_minimum_counts_and_language() -> None:
    """Clinical artifacts must have the required record counts and English-only text."""
    guidelines = _load_json(BUNDLE / "clinical" / "nasa_medical_guidelines.json")
    protocols = _load_json(BUNDLE / "clinical" / "triage_protocols.json")
    evidence = _load_json(BUNDLE / "clinical" / "nasa_evidence_cards.json")
    panels = _load_json(BUNDLE / "clinical" / "laboratory_panels_seed.json")
    assert len(guidelines) >= 12
    assert len(protocols) >= 8
    assert len(evidence) >= 10
    assert len(panels) == 24
    for guideline in guidelines:
        assert guideline["threshold_source"]
        assert guideline["citation"]
        assert guideline["provenance_ids"]
        if guideline["threshold_source"] == "PROJECT_SIMULATION":
            assert "demo" in " ".join(guideline["limitations"]).lower()
    for protocol in protocols:
        assert 3 <= len(protocol["steps"]) <= 7
        assert protocol["escalate_if"]
        assert protocol["provenance_ids"]
    for card in evidence:
        assert card["nasa_report_id"]
        assert card["source_url"].startswith("https://")
        assert card["provenance_ids"]
    for panel in panels:
        assert panel["source_type"] == "SYNTHETIC"
        assert panel["mission_day"] in {1, 30, 90, 180}
        assert panel["results_detail"]
        assert all(result["provenance_id"] for result in panel["results_detail"])


def test_bundle_has_no_russian_text_in_serialized_data() -> None:
    """No Cyrillic characters may leak into JSON/JSONL artifact content."""
    paths = [path for path in BUNDLE.rglob("*") if path.suffix in {".json", ".jsonl"} and path.is_file()]
    assert paths
    for path in paths:
        text = path.read_text(encoding="utf-8")
        assert not any("\u0400" <= char <= "\u04FF" for char in text), f"Russian text leaked into {path}"


def test_frontend_mirror_contains_offline_data() -> None:
    """The frontend static mirror must include the demo JSON/JSONL data."""
    required = [
        FRONTEND_DATA / "telemetry_stream_60m.jsonl",
        FRONTEND_DATA / "telemetry_180d.json",
        FRONTEND_DATA / "nasa_baselines.json",
        FRONTEND_DATA / "astronaut_profiles.json",
        FRONTEND_DATA / "synthetic" / "anomaly_manifest.json",
        FRONTEND_DATA / "synthetic" / "generation_config.json",
        FRONTEND_DATA / "clinical" / "nasa_medical_guidelines.json",
        FRONTEND_DATA / "clinical" / "triage_protocols.json",
        FRONTEND_DATA / "clinical" / "nasa_evidence_cards.json",
        FRONTEND_DATA / "clinical" / "laboratory_panels_seed.json",
    ]
    for path in required:
        assert path.exists(), f"Missing frontend mirror artifact: {path}"


def test_nasa_originals_match_download_manifest() -> None:
    """Preserved original files must match the recorded SHA-256 and size."""
    manifest = _load_json(BUNDLE / "manifests" / "download_manifest.json")
    assert len(manifest) >= 28
    for row in manifest:
        path = ROOT / row["local_path"]
        assert path.exists(), f"Missing original NASA file: {path}"
        assert path.stat().st_size == row["actual_size"]
        import hashlib

        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == row["sha256"], f"Checksum mismatch for {path}"


def test_reports_state_fallback_and_quality_status() -> None:
    """Bundle, provenance, ingestion, quality, and readiness reports must be explicit."""
    bundle = _load_json(BUNDLE / "bundle_manifest.json")
    assert bundle["fallback_status"] in {"NONE", "CACHE_FALLBACK", "SYNTHETIC_FALLBACK", "UNAVAILABLE"}
    assert bundle["offline_ready"] is True
    assert bundle["nasa_continuous_telemetry_available"] is False
    assert bundle["validation_errors"] == []
    provenance = _load_json(BUNDLE / "provenance" / "provenance_manifest.json")
    assert provenance["fallback_status"] in {"NONE", "CACHE_FALLBACK", "SYNTHETIC_FALLBACK", "UNAVAILABLE"}
    quality = _load_json(BUNDLE / "manifests" / "data_quality_report.json")
    assert quality["status"] in {"VALID", "VALID_WITH_WARNINGS"}
    assert quality["continuous_telemetry_available"] is False
    ingestion = _load_json(BUNDLE / "manifests" / "ingestion_report.json")
    assert ingestion["restricted_files_downloaded"] == 0
    assert ingestion["accepted_studies"] > 0
    assert ingestion["rejected_studies"] > 0
    readiness = _load_json(BUNDLE / "manifests" / "spec1_readiness_report.json")
    assert readiness["readiness_status"] in {"READY_FOR_SPEC_2", "READY_WITH_LIMITATIONS", "NOT_READY"}
    assert readiness["discovery_statistics"]["accepted_studies"] > 0
    assert readiness["ingestion_statistics"]["restricted_files_downloaded"] == 0
    assert readiness["quality_statistics"]["schema_validation_errors"] == 0
    assert readiness["limitations"]


def test_synthetic_generation_config_is_deterministic() -> None:
    """The generation config must expose seed, generator versions, and scenarios."""
    config = _load_json(BUNDLE / "synthetic" / "generation_config.json")
    assert config["seed"] == 20260501
    assert config["stream"]["source_type"] == "SYNTHETIC"
    assert config["stream"]["ticks_per_astronaut"] == 3600
    assert config["stream"]["total_ticks"] == 7200
    assert config["daily"]["days"] == 180
    assert len(config["crew"]) == 2
    assert {profile["astronaut_id"] for profile in config["crew"]} == {"A1", "A2"}
    assert all(profile["source_type"] == "SYNTHETIC" for profile in config["crew"])


def test_radiation_evidence_rejects_non_radiation_studies() -> None:
    """Prompt-suggested radiation studies must be audited, not silently adopted."""
    radiation = _load_json(BUNDLE / "provenance" / "radiation_evidence.json")
    rejected_ids = {row["study_id"] for row in radiation["rejected_reference_audit"]}
    assert {"OSD-977", "OSD-968", "OSD-898", "OSD-989"} <= rejected_ids
    supporting_ids = {row["study_id"] for row in radiation["supporting_osdr_studies"]}
    assert supporting_ids, "At least one inspected radiation-related OSDR study must be listed"
    assert radiation["demo_thresholds"]["threshold_source"] == "PROJECT_SIMULATION"


def test_data_dictionary_reports_actual_counts() -> None:
    """The data dictionary must include actual row counts and required tables."""
    dictionary = _load_json(BUNDLE / "provenance" / "data_dictionary.json")
    assert dictionary["counts"]["stream_ticks"] == 7200
    assert dictionary["counts"]["daily_records"] == 360
    assert dictionary["counts"]["baselines"] == 4
    assert dictionary["counts"]["anomalies"] == 4
    assert dictionary["counts"]["laboratory_results"] > 1000
    for table in REQUIRED_TABLES:
        assert table in dictionary["required_tables"]
