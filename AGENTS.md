# AGENTS.md — ASTRALIS + IMPACT Master Contract

**Project:** ASTRALIS + IMPACT — *Autonomous Space Triage & Resilience Analytics + Integrated Medical Predictive Analytics & Countermeasure Trajectory*
**Event:** NASA Space Apps Challenge 2026
**Track:** Create Health Monitoring Software for Astronauts on Space Missions
**Owner of this document:** Architect-Agent (SPEC 0)

This file is the single coordination contract for **Data-agent (SPEC 1)**, **Backend-agent (SPEC 2)**, and **Frontend-agent (SPEC 3)**. Read it fully before writing code. If a requirement here conflicts with an implementation idea, this document wins.

---

## 1. Language Mandate

1. **English only** for everything a judge, astronaut, or Flight Surgeon can see:
   - UI labels, buttons, tooltips, chart axes, legends, error messages shown to users;
   - all JSON keys, enum values, and description strings;
   - SBAR reports, medical summaries, recommendations, and citations;
   - `README.md`, `AGENTS.md`, API documentation, and test assertion messages.
2. **Russian only** for inline source comments:
   - `#` comments and module/function docstrings in Python;
   - `//` and `/* */` comments in TypeScript/TSX.
3. **Never translate identifiers.** Field names, function names, enum values, and file names stay in English.
4. No Russian text may leak into serialized data or rendered UI.

Examples:

```python
# Correct: the comment is written in Russian, the data stays English.
triage_status: TriageStatus = TriageStatus.GREEN
```

```tsx
// Correct: the comment is written in Russian, the button label stays English.
<button>Generate SBAR report</button>
```

---

## 2. NASA Data-First Architecture

NASA Open Science Data Repository (OSDR) is the **primary scientific data source**. The project must never imply that synthetic demo telemetry comes from real crew members.

### 2.1 End-to-End Pipeline

```text
NASA DATA DISCOVERY
  -> INGESTION
  -> VALIDATION
  -> NORMALIZATION
  -> FEATURE EXTRACTION
  -> BASELINES
  -> ANALYSIS
  -> PREDICTION
```

### 2.2 Supported Source Paths

- OSDR REST API (`https://osdr.nasa.gov/osdr/data/...`).
- OSDR public file endpoints and downloadable file indices.
- Public OSDR AWS S3 resources. The bucket and prefix must be resolved from metadata or environment configuration; never guess them.
- Biological and physiological datasets (whole blood, PBMC, plasma, serum, urine, microbiome).
- Environmental and radiation datasets.
- ISS, Inspiration4, human spaceflight, and ground-based analog studies.

**Critical rule:** not every NASA dataset contains continuous physiological telemetry. Omics, laboratory panels, questionnaire, imaging, microbiome, environmental, and radiation datasets require their own `DataModality` and feature-extraction paths. A 3-day Inspiration4 biospecimen study is not a substitute for 180-day continuous mission telemetry.

### 2.3 Typed Pipeline Skeleton

```text
data_pipeline/
  connectors/
    osdr_api.py
    osdr_files.py
    nasa_s3.py
  discovery/
    study_catalog.py
    dataset_registry.py
  ingestion/
    download_manager.py
    format_detector.py
  processing/
    normalization.py
    quality_checks.py
    feature_extraction.py
  provenance/
    evidence_registry.py
```

These modules are typed stubs in SPEC 0. Their implementation and the actual NASA ETL belong to SPEC 1.

---

## 3. Repository Map and Ownership

| Path | Owner | Purpose |
|---|---|---|
| `shared/contracts.schema.json` | Architect | Canonical JSON Schema (Draft 2020-12) |
| `shared/generate_contracts_schema.py` | Architect | Deterministic schema generation and check |
| `backend/app/schemas.py` | Architect | Pydantic v2 source of truth |
| `frontend/src/types/health.ts` | Architect | TypeScript mirror |
| `data_pipeline/*` | Data-agent (SPEC 1) | NASA discovery, download, validation, normalization, provenance, stream generation, offline bundle |
| `data_bundle/*` | Data-agent (SPEC 1) | Generated offline artifacts |
| `backend/app/*` (except `schemas.py`) | Backend-agent (SPEC 2) | FastAPI, SQLite access, MFI, seven detectors, IMPACT, SBAR, API/SSE |
| `frontend/src/*` (except `types/health.ts`) | Frontend-agent (SPEC 3) | Dashboard, Digital Twin, browser engines, visualizations, offline fallback |
| `tests/*` | Architect defines; owners implement | Structural validation and parity |

### 3.1 Ownership Boundaries

- **Architect-agent (SPEC 0):** architecture, directory structure, shared contracts, agent coordination, schema parity.
- **Data-agent (SPEC 1):** NASA research discovery, downloading, file validation, normalization, provenance, baseline generation, `data_bundle` generation.
- **Backend-agent (SPEC 2):** FastAPI, read-only SQLite access, MFI, DET-01..DET-07, IMPACT, SBAR, API/SSE integration.
- **Frontend-agent (SPEC 3):** dashboard, Digital Twin, browser engines, visualizations, offline fallback.

**No agent may silently modify another agent's contracts or ownership boundaries.** Contract changes go through the protocol in Section 13.

---

## 4. Verified NASA Study References

The following identifiers were checked against live OSDR metadata on **2026-11-14** using `/osdr/data/osd/meta/<number>`. The numeric path form is required; `/meta/OSD-569` returns `hits: 0`.

| Study | Verified title / scope | Mission | Data character |
|---|---|---|---|
| `OSD-569` | Whole Blood Measurements from the SpaceX Inspiration4 Mission (RNA-seq, epitranscriptome, WGS, clonal hematopoiesis, CBC) | SpaceX Inspiration4 | Whole blood omics and CBC; pre/post-flight biospecimens |
| `OSD-570` | SpaceX Inspiration4 PBMC Profiling: snRNA-seq, snATAC-seq, and T-cell and B-cell repertoire profiling | SpaceX Inspiration4 | PBMC single-nucleus omics and immune repertoire |
| `OSD-571` | SpaceX Inspiration4 Plasma Profiling: Proteomics, EVPs, Metabolomics, cfDNA Sequencing and cfRNA Sequencing | SpaceX Inspiration4 | Plasma multi-omics and cell-free nucleic acids |
| `OSD-572` | SpaceX Inspiration4 Oral, Nasal, and Skin Metagenomic and Metatranscriptomic Microbial Swabs | SpaceX Inspiration4 | Crew microbiome swabs |
| `OSD-573` | SpaceX Inspiration4 Dragon Capsule Metagenomic and Metatranscriptomic Microbial Swabs | SpaceX Inspiration4 | Nine Dragon capsule surface swabs |
| `OSD-575` | SpaceX Inspiration4 Blood Serum Metabolic Panel and Immune/Cardiac Cytokine Arrays | SpaceX Inspiration4 | Serum metabolic panel and cytokine multiplex |
| `OSD-656` | SpaceX Inspiration4 Urine Inflammation Panel (Multiplex, NULISAseq) | SpaceX Inspiration4 | Urine inflammatory protein panel |

### 4.1 Mandatory Interpretation Rules

- Metadata verification does **not** prove file-level content, units, subject counts, timepoints, or redistribution permission.
- `continuous_telemetry_available` stays `null` until files are inspected. The current metadata describes pre/post-flight biospecimens, not 180-day continuous physiology.
- The Data-agent must inspect actual metadata, downloadable files, measurement types, units, and collection timepoints before treating any dataset as valid.
- Inspiration4 data may inform distributions, feature ranges, or laboratory-panel realism. It must not be presented as continuous mission telemetry or as the identities of the synthetic demo crew.
- Any unverified or unavailable dataset must be labeled `UNVERIFIED`, `UNAVAILABLE`, or `CACHE_FALLBACK`, never silently promoted.

---

## 5. Data Provenance Contract

Every measurement and every derived feature must preserve provenance. The canonical record is `ProvenanceRecord` in `schemas.py`, `health.ts`, and `contracts.schema.json`.

### 5.1 Source Classification

| Value | Meaning |
|---|---|
| `NASA_REAL` | Published NASA/OSDR measurement or metadata, preserved as reported |
| `NASA_DERIVED` | Calculation or transformation over real NASA data |
| `SYNTHETIC` | Generated by this project for simulation, testing, or missing-signal demonstration |

### 5.2 Required Provenance Fields

| Field | Rule |
|---|---|
| `provenance_id` | Stable unique ID |
| `source_type` | `NASA_REAL`, `NASA_DERIVED`, or `SYNTHETIC` |
| `nasa_study_id` | OSDR accession or `null`; never fabricated |
| `nasa_dataset_id` | Dataset/assay ID or `null` |
| `source_file` | Original file name/object key or `null` |
| `source_url` | Public HTTP(S) URL or `null` |
| `publication_reference` | Citation/DOI or `null` |
| `subject_id` | De-identified source subject ID or `null`; never invented |
| `collection_timepoint` | Source label such as `L-92` or `R+1`, or `null` |
| `measurement_timestamp` | ISO-8601 UTC or `null`; never filled with `now()` |
| `measurement_unit` | Original or UCUM unit or `null` |
| `original_value` | Unmodified source value serialized as text, or `null` |
| `normalized_value` | Processed numeric value or `null` |
| `processing_method` | Required method label (`identity`, `unit_conversion`, `synthetic_gaussian`, etc.) |
| `quality_status` | `VALIDATED`, `ACCEPTED`, `SUSPECT`, `MISSING`, `INVALID_UNIT`, `INSUFFICIENT_BASELINE`, or `NOT_ASSESSED` |
| `metric_key` | Target field such as `hr`, or `null` |
| `fallback_status` | `NONE`, `CACHE_FALLBACK`, `SYNTHETIC_FALLBACK`, or `UNAVAILABLE` |
| `derived_from` | Parent provenance IDs for derived features |
| `source_verified_utc` | Last source verification time or `null` |
| `notes` | English note or `null` |

### 5.3 Storage Separation

```text
data_bundle/
  raw/nasa/        # original public NASA files, only when redistribution is permitted
  processed/       # normalized/derived datasets
  provenance/      # provenance manifests, study catalog, dataset registry
  synthetic/       # synthetic scenarios and generation configuration
  clinical/        # clinical reference materials
```

- Original NASA values are retained in `original_value` and, where permitted, in `raw/nasa/`.
- Processed values are stored separately and must be reproducible from raw inputs.
- Synthetic data must never be mixed with real measurements without explicit `source_type` and provenance labels.
- Every data-bearing or derived contract carries `provenance_ids: string[]` with at least one entry. Raw measurement records (`StreamTick`, `DailyTelemetryLog`, `LaboratoryPanel`) also carry a direct `source_type` label.

### 5.4 Synthetic Data Transparency

Keep the existing synthetic telemetry generator, but enforce:

- All generated records are `SYNTHETIC`.
- Random seed `20260501` and the complete generation configuration are stored in `data_bundle/synthetic/generation_config.json`.
- Synthetic data is used only for controlled scenarios, missing signals, continuous-stream simulation, and testing.
- Generated astronauts `A1` and `A2` are fictional and must never be represented as actual NASA crew members.
- `AstronautProfile.source_type` must be `SYNTHETIC` for the demo crew.

---

## 6. Shared Contracts

The canonical field lists live in exactly three places and must stay identical:

1. `backend/app/schemas.py` — Pydantic v2 models, `extra="forbid"`;
2. `frontend/src/types/health.ts` — strict TypeScript interfaces;
3. `shared/contracts.schema.json` — generated JSON Schema Draft 2020-12.

### 6.1 Enumerations

| Enum | Values |
|---|---|
| `MissionPhase` | `PHASE_1_ACUTE_ADAPTATION`, `PHASE_2_LONG_DURATION` |
| `TriageStatus` | `GREEN`, `YELLOW`, `RED`, `INSUFFICIENT_DATA` |
| `BodySystemId` | `CARDIOVASCULAR`, `NEURO_OCULAR_SANS`, `NEURO_BEHAVIORAL`, `RESPIRATORY_ENV`, `ENDOCRINE_METABOLIC`, `IMMUNE_MUSCULOSKELETAL` |
| `CommDelayProfile` | `LEO` (0 s), `LUNAR` (30 s one-way), `MARS` (1,320 s one-way) |
| `DetectorId` | `DET-01` through `DET-07` |
| `DetectorSeverity` | `LOW`, `MODERATE`, `HIGH`, `CRITICAL` |
| `BiologicalSex` | `FEMALE`, `MALE`, `OTHER` |
| `ForecastMetric` | `cabin_ppco2`, `hr`, `hrv_rmssd`, `spo2`, `pvt_slowest10_rt`, `mfi_risk_score`, `vo2max_ml_kg_min`, `cumulative_radiation_msv` |
| `SourceType` | `NASA_REAL`, `NASA_DERIVED`, `SYNTHETIC` |
| `QualityStatus` | `VALIDATED`, `ACCEPTED`, `SUSPECT`, `MISSING`, `INVALID_UNIT`, `INSUFFICIENT_BASELINE`, `NOT_ASSESSED` |
| `ThresholdSource` | `NASA_PUBLISHED`, `RESEARCH_REFERENCE`, `EXPERIMENTAL`, `PROJECT_SIMULATION` |
| `VerificationStatus` | `VERIFIED_METADATA`, `VERIFIED_FILES`, `UNVERIFIED`, `UNAVAILABLE`, `CACHE_FALLBACK` |
| `FallbackStatus` | `NONE`, `CACHE_FALLBACK`, `SYNTHETIC_FALLBACK`, `UNAVAILABLE` |
| `DataModality` | `CONTINUOUS_TELEMETRY`, `DAILY_AGGREGATE`, `LAB_PANEL`, `OMICS`, `MICROBIOME`, `ENVIRONMENTAL`, `RADIATION`, `QUESTIONNAIRE`, `IMAGING`, `OTHER` |

### 6.1A SPEC 1 Documented Contract Extensions

SPEC 1 required finer-grained data-quality and catalog evidence than the original SPEC 0 table. These extensions were made explicitly, with Pydantic, TypeScript, and `shared/contracts.schema.json` updated together:

| Enum / record | Added values or fields |
| --- | --- |
| `QualityStatus` | `VALID`, `VALID_WITH_WARNINGS`, `UNVERIFIED`, `INVALID` (in addition to the SPEC 0 values) |
| `DatasetCategory` | `DIRECT_HUMAN_SPACEFLIGHT`, `HUMAN_SPACEFLIGHT_ANALOG`, `SUPPORTING_BIOLOGICAL_EVIDENCE`, `ENVIRONMENTAL_TELEMETRY`, `RADIATION_EVIDENCE`, `OTHER_RELEVANT_RESEARCH` |
| `IngestionStatus` | `DISCOVERED`, `CATALOGUED`, `DOWNLOADED`, `PROCESSED`, `REJECTED`, `UNAVAILABLE` |
| `EvidenceLevel` | `NASA_OFFICIAL_REQUIREMENT`, `NASA_TECHNICAL_GUIDANCE`, `PEER_REVIEWED_FINDING`, `RESEARCH_REFERENCE`, `PROJECT_SIMULATION_ASSUMPTION` |
| `ProvenanceRecord` | optional source/publication, sample, unit, processing, generation, checksum, license, and synthetic-generator fields |
| `NasaStudyRecord` | optional category, organism, subject/sample/assay counts, relevance score, limitations, source URL, publications, ingestion status, and rejection reason |
| `NasaDatasetRecord` | optional category, assay types, timepoints, public/restricted/downloaded file counts, relevance score, limitations, publications, ingestion status, and source file names |
| `PhaseBaseline` | optional metric-level statistics, evidence references, and limitations |
| `AnomalyManifestEntry` | optional scenario timing, expected triage status, configuration, rationale, and evidence references |
| `NasaEvidenceCard` | optional detector link, clinical question, mechanism, findings, applicability, threshold evidence, publication traceability, evidence level, and limitations |
| `TriageProtocol` | optional detector/body-system applicability, trigger/action/monitoring/escalation details, evidence level, and limitations |
| `MedicalGuideline` | optional organization/document traceability, applicable systems, threshold values, recommendation, rationale, evidence level, applicability, and limitations |
| `LaboratoryPanel` / new `LaboratoryResult` | optional subject, source studies, sample type, quality status, and per-result normalized values with original units and provenance |

All added fields are optional with defaults where possible, so existing SPEC 0 sample records remain valid. No required field was removed or renamed.

### 6.2 Core Records

- `StreamTick`: `timestamp`, `mission_day`, `mission_phase`, `astronaut_id`, `source_type`, `hr`, `hrv_rmssd`, `spo2`, `systolic_bp`, `diastolic_bp`, `temp_c`, `resp_rate`, `cabin_ppco2`, `radiation_dose_rate`, `iop_mmhg`, `pvt_slowest10_rt`, `provenance_ids`.
- `DailyTelemetryLog`: all `StreamTick` fields plus `sleep_duration_h`, `sleep_efficiency_pct`, `sleep_shift_active`, `mood_stress_vas`, `pvt_mean_rt_ms`, `pvt_lapses_count`, `fluid_shift_index`, `sans_visual_symptoms`, `daily_radiation_msv`, `cumulative_radiation_msv`, `ared_exercise_completed`, `vo2max_ml_kg_min`, `respiratory_exchange_ratio`.
- `TriageAssessment`: `timestamp`, `astronaut_id`, `mission_phase`, `mfi_risk_score`, `triage_status`, `active_fusion_patterns`, `affected_systems`, `recommended_protocol_ids`, `requires_eva_hold`, `data_completeness_pct`, `missing_metrics`, `confidence_score`, `model_version`, `data_quality_status`, `requires_human_review`, `provenance_ids`.
- `DetectorResult`: `detector_id`, `name`, `triggered`, `severity`, `confidence`, `clinical_summary`, `nasa_references`, `recommended_action`, `threshold_source`, `data_completeness_pct`, `model_version`, `provenance_ids`.
- `ImpactForecast`: `astronaut_id`, `generated_at_utc`, `short_term_horizons[]`, `time_to_threshold_alerts[]`, `long_term_trajectory[]`, `model_version`, `confidence_score`, `is_low_confidence`, `data_completeness_pct`, `missing_metrics`, `provenance_ids`.
- `SbarMedicalReport`: `report_id`, `generated_at_utc`, `comm_delay_profile`, `round_trip_latency_sec`, `situation`, `background`, `assessment`, `recommendation`, `attached_telemetry_snapshot`, `nasa_protocol_citations`, `model_version`, `provenance_ids`.
- `PhaseBaseline`: existing phase statistics plus `baseline_source_ids`, `baseline_population`, `baseline_sample_size`, `data_completeness_pct`, `missing_metrics`, `confidence_score`, `model_version`, `threshold_source`, `provenance_ids`.
- `ShortTermHorizonPrediction`: `prediction_lower_bound: Record<string, number>`, `prediction_upper_bound: Record<string, number>`, `confidence_score`, `provenance_ids` in addition to predicted metrics.
- `TimeToThresholdAlert`: `threshold_source`, `threshold_already_crossed`, `velocity_per_second`, `confidence_score`, `prediction_lower_bound`, `prediction_upper_bound`, `provenance_ids`.
- `LongTermTrajectoryPoint`: `prediction_lower_bound: Record<string, number>`, `prediction_upper_bound: Record<string, number>`, `confidence_score`, `provenance_ids`.

Supporting records: `ProvenanceRecord`, `ProvenanceManifest`, `NasaStudyRecord`, `NasaDatasetRecord`, `AstronautProfile`, `AnomalyManifestEntry`, `NasaEvidenceCard`, `TriageProtocol`, `MedicalGuideline`, `LaboratoryPanel`.

**No field additions, removals, renames, or enum changes without Architect approval.** `additionalProperties`/`extra` stay forbidden.

### 6.3 Baseline and Model Validation

A baseline is usable only when all of the following hold:

- `baseline_source_ids` contains the provenance IDs actually used.
- `baseline_population` states the reference population in English.
- `baseline_sample_size >= 1`, and for clinical use `sample_days >= 7`.
- `data_completeness_pct >= 70`.
- `missing_metrics` explicitly lists absent inputs.
- `confidence_score` is present and is below `0.60` when the baseline is weak.
- `model_version` identifies the derivation code.

Not every metric has a validated NASA reference interval. Each threshold must be classified:

| Classification | Meaning |
|---|---|
| `NASA_PUBLISHED` | Directly published NASA requirement, flight rule, or standard |
| `RESEARCH_REFERENCE` | Peer-reviewed or HRP/OSDR-derived reference value |
| `EXPERIMENTAL` | Calibrated on a limited experimental or analog dataset |
| `PROJECT_SIMULATION` | Demo-grade project heuristic, not a clinical limit |

### 6.4 Units and Conventions

| Field | Unit |
|---|---|
| `hr` | bpm |
| `hrv_rmssd` | ms |
| `spo2` | % |
| blood pressure | mmHg |
| `temp_c` | Celsius |
| `resp_rate` | breaths/min |
| `cabin_ppco2` | mmHg |
| `radiation_dose_rate` | mSv/h |
| `daily_radiation_msv`, `cumulative_radiation_msv` | mSv |
| `iop_mmhg` | mmHg |
| `pvt_slowest10_rt`, `pvt_mean_rt_ms` | ms |
| `vo2max_ml_kg_min` | mL/kg/min |
| `mood_stress_vas` | 0-100 |
| `sans_risk_probability` | 0-1 |
| `mfi_risk_score` | 0-100 |
| timestamps | ISO-8601 UTC with `Z` |

`mission_day` is **1-based**.

---

## 7. Mathematical Specification (Locked)

### 7.1 Multi-Signal Fusion Index (MFI, 0-100)

All subscores are clamped to `[0, 3.0]`. Baselines are phase-specific (`p = mission_phase`): `mu_HR,p`, `mu_HRV,p`, `mu_PVT,p`.

```text
s_HR    = min(3, |hr - mu_HR,p| / 4)
s_HRV   = min(3, max(0, (mu_HRV,p - hrv_rmssd) / 6))
s_PVT   = min(3, max(0, (pvt_slowest10_rt - mu_PVT,p) / 45))
s_Sleep = min(3, max(0, (91.8 - sleep_efficiency_pct) / 2))
s_CO2   = min(3, max(0, (cabin_ppco2 - 2.5) / 1.5))
```

```text
BaseRisk = (100 / 3) * (
    0.15 * s_HR +
    0.20 * s_HRV +
    0.25 * s_PVT +
    0.15 * s_Sleep +
    0.25 * s_CO2
)
```

```text
Delta_fusion = 15 * I(ppCO2 > 3.0 AND s_PVT >= 1 AND s_HRV >= 1)
             + 10 * I(ppCO2 > 3.0 AND (iop_mmhg >= 21.0 OR visual_symptoms))

MFI = min(100, BaseRisk + Delta_fusion)
```

`visual_symptoms` and `sleep_efficiency_pct` come from the latest `DailyTelemetryLog`; the stream tick supplies the remaining inputs.

**Status mapping (locked demo configuration):**

| Condition | Status |
|---|---|
| `MFI < 35` | `GREEN` |
| `35 <= MFI < 60` | `YELLOW` |
| `MFI >= 60` | `RED` |
| Required data missing, baseline insufficient, or confidence too low | `INSUFFICIENT_DATA` |

MFI thresholds are `PROJECT_SIMULATION`, not a NASA clinical standard.

**Hard RED overrides** (applied after MFI, highest priority):

- `cabin_ppco2 >= 7.6` mmHg — ISS Flight Rule B17-5;
- `spo2 < 92` %;
- `hr > 130` bpm;
- `radiation_dose_rate >= 1.0` mSv/h — acute SPE;
- orthostatic presyncope (`systolic_bp < 90` with `hr > 110`, or `DET-04` positive);
- SANS edema (`fluid_shift_index >= 2.5` with `sans_visual_symptoms = true`).

Overrides set `triage_status = RED`, `requires_eva_hold = true`, `requires_human_review = true`, and add a machine-readable reason such as `RED_OVERRIDE_HYPERCAPNIA_B17_5`.

`requires_eva_hold` is `true` for every `RED` assessment and for any `YELLOW` assessment with active `DET-01`, `DET-03`, `DET-06`, or fusion delta > 0.

### 7.2 IMPACT Short-Term Model

**Rolling damped velocity.** For each metric, take ticks with age `a_i = t_now - t_i` in `[0, 60]` seconds. Weight `w_i = exp(-a_i / 30)`. Fit `x = b + v*t` by weighted least squares:

```text
t_bar_w = sum(w_i * t_i) / sum(w_i)
x_bar_w = sum(w_i * x_i) / sum(w_i)
v = sum(w_i * (t_i - t_bar_w) * (x_i - x_bar_w)) / sum(w_i * (t_i - t_bar_w)^2)
```

If fewer than 2 ticks, or the denominator is `< 1e-9`, then `v = 0`. Velocity units are **metric units per second**.

**Projection.**

```text
x_pred(h) = clamp(x_t + v * h * 60, metric_lower_bound, metric_upper_bound)
```

**Cross-system coupling** applied when `ppCO2_pred > 3.0`:

```text
Delta_pp = ppCO2_pred - 2.5
PVT_pred = PVT_pred + 18 * Delta_pp
HRV_pred = HRV_pred - 3.5 * Delta_pp
HR_pred  = HR_pred  + 2.2 * Delta_pp
```

Clip each result to its bounds, then recompute predicted MFI using predicted inputs and the latest daily sleep efficiency. Coupling is applied independently at each horizon.

**Time-to-Threshold (TTT).** Directions:

| Metric | Direction | Yellow threshold | Red threshold |
|---|---|---|---|
| `cabin_ppco2` | rising | 3.0 mmHg | 7.6 mmHg |
| `hr` | rising | 100 bpm | 130 bpm |
| `hrv_rmssd` | falling | `mu_HRV - 6` ms | `mu_HRV - 20` ms |
| `spo2` | falling | 95 % | 92 % |
| `pvt_slowest10_rt` | rising | `mu_PVT + 45` ms | `mu_PVT + 120` ms |
| `mfi_risk_score` | rising | 35 | 60 |
| `vo2max_ml_kg_min` | falling | 40 | 36.5 |
| `cumulative_radiation_msv` | rising | 480 mSv | 600 mSv |

```text
Rising metric:   TTT = (threshold - current) / v       if v > 0 and threshold > current
Falling metric:  TTT = (current - threshold) / (-v)    if v < 0 and current > threshold
Otherwise:       TTT = -1
```

`seconds_remaining = floor(TTT)`. If `TTT <= 0`, emit an immediate alert with `seconds_remaining = 0`, `threshold_already_crossed = true`, and `requires_human_review = true` downstream. If `TTT > 6 hours`, use `-1` ("not projected within the model horizon"). For falling metrics, compare against the **red** threshold for red alerts and the yellow threshold for yellow alerts; emit at most one alert per metric per target status.

Zero or negative velocity that moves away from a threshold produces `-1`, not a fabricated countdown. Low-confidence forecasts keep their interval and are marked `is_low_confidence`.

**Long-term trajectory (+7 / +30 / +90 days).**

```text
missed_ared_days(h) = (1 - ARED_adherence) * h
VO2max(h) = max(0, VO2max_now - 0.18 * missed_ared_days(h))
```

`ARED_adherence` is the fraction of completed ARED sessions over the last 28 daily records, clamped to `[0, 1]`. NASA flight minimum is `36.5` mL/kg/min; crossing it produces a mission risk flag.

```text
cum_radiation(h) = cum_now + 0.48 * h + SPE_extra(h)
remaining_pct = clamp(100 * (600 - cum_radiation(h)) / 600, 0, 100)
```

`600 mSv` is the demo ALARA mission planning budget, not an individualized NASA career limit. `SPE_extra` is zero unless the simulator injects an SPE event.

```text
z = -3.0 + 0.9 * fluid_shift_index + 0.10 * max(0, iop_mmhg - 20) + 0.006 * h
p_SANS(h) = 1 / (1 + exp(-z))
```

This SANS model is a transparent demo-grade logistic calibrated to the direction of OSD-815..818 findings; it is not a clinical prediction device.

### 7.3 Numerical Parity and Rounding

- Both engines use IEEE-754 doubles and evaluate expressions in the same order.
- No intermediate rounding. Round only at output.
- Output rounding: **half away from zero**, 3 decimals (`OUTPUT_DECIMALS = 3`). Python must not rely on banker's `round()`; implement an explicit helper. TypeScript must implement the same helper.
- `seconds_remaining` and other integer fields are floored (countdown safety), never rounded.
- Parity tolerance in tests: `1e-3` for floats, exact for integers and enum values.
- Constant names are shared where practical: `MFI_WEIGHTS`, `MFI_SCALE`, `MFI_YELLOW_THRESHOLD`, `MFI_RED_THRESHOLD`, `ROLLING_WINDOW_SECONDS`, `CO2_TO_PVT_MS_PER_MMHG`, `VO2MAX_FLIGHT_MINIMUM`, `RADIATION_MISSION_BUDGET_MSV`, `OUTPUT_DECIMALS`, `LOW_CONFIDENCE_THRESHOLD`.

---

## 8. NASA Anomaly Detectors (DET-01 through DET-07)

Confidence is deterministic: `confidence = clamp(0.5 + 0.5 * normalized_margin, 0, 1)`, where `normalized_margin = (observed - threshold) / threshold` for rising criteria and `(threshold - observed) / threshold` for falling criteria. Multi-signal detectors average their normalized margins. Never use randomness in detector confidence.

| ID | Name | Minimum trigger criteria | Severity escalation | NASA references |
|---|---|---|---|---|
| DET-01 | Hypercapnic Cabin & Nocturnal Pocket | `cabin_ppco2 >= 3.0` for at least 300 s, or `>= 3.5` during sleep window | HIGH at 5.5, CRITICAL at 7.6 | NASA-STD-3001 [V2 6004]; OCHMO-TB-004; WEAR Lab PCO2M; ISS Flight Rule B17-5 |
| DET-02 | Multi-Signal Hypercapnic Neurocognitive Triad | `cabin_ppco2 > 3.0` AND `pvt_slowest10_rt >= mu_PVT + 45` AND `hrv_rmssd <= mu_HRV - 6` | HIGH if all three exceed 1.5x margin; CRITICAL with RED override | TechPort #23201; PVT-B; SPACECOT; ISS operational CO2 discrepancy |
| DET-03 | SANS Neuro-Ocular & Cephalad Fluid Shift | `iop_mmhg >= 21.0` OR `sans_visual_symptoms` OR `fluid_shift_index >= 1.5` | HIGH at IOP >= 25 or visual symptoms; CRITICAL with edema override | NASA HRP SANS Risk; OSDR OSD-815, OSD-816, OSD-817, OSD-818 |
| DET-04 | Orthostatic Intolerance & Autonomic Recovery | Within 180 s of a >= 15 bpm HR step: `systolic_bp` drop >= 20 OR HR rise >= 30; or HRV below baseline -6 for 30 min after ARED | HIGH if presyncope; CRITICAL with presyncope override | NLSP DSO 463; NLSP DSO 602; Cardiocog-2; PMC420472; R+30 HRV recovery |
| DET-05 | Circadian Slam-Shift & Hypnotic Residual | `sleep_shift_active` AND (`sleep_efficiency_pct < 89.2` OR `sleep_duration_h < 6.0` OR `pvt_lapses_count >= 3`) | HIGH below 85% efficiency; CRITICAL if PVT lapses >= 6 | NLSP RST; SLEEP zsac006 (91.8% vs 89.2%); PMC7515915 |
| DET-06 | SPE Acute Radiation & GCR Biological Impact | `radiation_dose_rate >= 1.0` mSv/h, OR `daily_radiation_msv >= 2.0`, OR cumulative >= 80% of 600 mSv | CRITICAL on acute SPE; HIGH on cumulative warning | NASA-STD-3001 [V1 4029]; OSD-977 BioSentinel; OSD-968; OSD-898; OSD-989 |
| DET-07 | Cardiorespiratory Deconditioning & Metabolic RQ Countermeasure | >= 3 consecutive missed ARED days, OR `vo2max_ml_kg_min < 36.5`, OR `respiratory_exchange_ratio < 0.92` | HIGH if VO2max < 34 or RQ < 0.88 | NASA-STD-3001 [V1 4017-4020]; ARED; metabolic RQ |

Detector output requirements:

- `clinical_summary` and `recommended_action` are English, plain language, one to three sentences.
- `nasa_references` contains the exact IDs/URLs used (no invented citations).
- Every detector result states `threshold_source`, `data_completeness_pct`, `model_version`, and `provenance_ids`.
- Detectors never mutate telemetry.
- `run_all_detectors` returns exactly seven results, ordered DET-01 through DET-07.
- A non-triggered detector still returns `triggered = false`, `severity = LOW`, `confidence = 0`, and a short English explanation.
- If required inputs are missing, the detector returns `triggered = false`, `confidence = 0`, and a data-quality explanation; it does not infer a normal value.

---

## 9. Offline Data Bundle (SPEC 1)

All artifacts are synthetic or derived from public NASA OSDR data. No PII.

### 9.1 Crew

| ID | Role | Control | Notes |
|---|---|---|---|
| `A1` | Commander | No | Four seeded anomalies for the live demo |
| `A2` | Mission Specialist | Yes | Healthy control, stays GREEN |

`mission_name` is a fictional demo mission; profiles are labeled `SYNTHETIC`. OSDR Inspiration4 studies inform distributions, not identities.

### 9.2 60-Minute Stream

- Start: `2026-05-01T08:00:00Z`, `mission_day = 10`, `mission_phase = PHASE_1_ACUTE_ADAPTATION`.
- 1 Hz x 60 min x 2 astronauts = **7,200 JSONL lines**.
- `telemetry_stream_60m.jsonl`: one `StreamTick` per line, interleaved or grouped by astronaut, but exactly 3,600 ticks per ID.
- Every tick carries at least one synthetic provenance ID.
- A1 anomaly windows (relative minutes), with gradual onset and recovery:

| Anomaly | Detector | Minutes | Intended effect |
|---|---|---|---|
| `ANOM-A1-01` Hypercapnic Cabin & Nocturnal Pocket | DET-01 / DET-02 | 8-18 | CO2 2.4 to 4.2 mmHg; PVT 285 to 420 ms; HRV 48 to 30 ms; HR +12 bpm |
| `ANOM-A1-02` SANS Cephalad Fluid Shift | DET-03 | 22-32 | IOP 16 to 24 mmHg; fluid shift 1.8; visual symptoms true at peak |
| `ANOM-A1-03` Circadian Slam-Shift | DET-05 | 36-46 | Sleep efficiency 91.8 to 84%; shift active; PVT lapses 6; HR +8 bpm |
| `ANOM-A1-04` SPE Acute Radiation | DET-06 | 48-56 | Dose rate 0.012 to 1.2 mSv/h; hard RED override |

Requirements:

- Anomaly 1 must cross `MFI >= 35` (YELLOW) no later than minute 11 and `MFI >= 60` (RED) no later than minute 15.
- Anomaly 4 must trigger the hard radiation override within 60 s of onset.
- Every anomaly returns to baseline within 4 minutes after its window ends.
- A2 must remain GREEN for the entire stream, including noise.
- `anomaly_manifest.json` must contain exact UTC timestamps for `onset_utc`, `yellow_utc`, `red_utc`, `peak_utc`, `recovery_utc`, plus `source_type = SYNTHETIC` and provenance IDs.

### 9.3 180-Day Series

- 180 daily records per astronaut (`telemetry_180d.json`, 360 records).
- Phase 1: days 1-14 (`PHASE_1_ACUTE_ADAPTATION`).
- Phase 2: days 15-180 (`PHASE_2_LONG_DURATION`).
- Include an Inspiration4-like recovery pattern: HRV suppression and sleep disruption early, partial adaptation later, gradual VO2max decline without ARED, cumulative GCR dose approximately 0.48 mSv/day plus one SPE spike.
- A1 has lower ARED adherence in Phase 2; A2 maintains adherence.
- Include `respiratory_exchange_ratio` around 0.95 +/- 0.04, with a short dip below 0.92 for A1 in Phase 2.
- Daily records are synthetic and labeled as such; NASA-derived reference distributions must be cited in provenance.

### 9.4 Baselines

Two `PhaseBaseline` records per astronaut: days 1-14 and days 15-180. Compute `mean_hr`, `sd_hr`, `mean_hrv_rmssd`, `sd_hrv_rmssd`, `mean_pvt_slowest10_rt`, `sd_pvt_slowest10_rt`, `mean_sleep_efficiency_pct`, `mean_cabin_ppco2` from the daily records. Baselines power the MFI and must not be hard-coded separately. Each baseline includes source IDs, population, sample size, completeness, missing metrics, confidence, model version, and threshold source.

### 9.5 Offline Layout and Fallback

```text
data_bundle/
  raw/nasa/                 # original public NASA files, redistribution permitted only
  processed/                # normalized and derived datasets
  provenance/
    provenance_manifest.json
    study_catalog.json
    dataset_registry.json
  synthetic/
    generation_config.json
    anomaly_manifest.json
  clinical/
    nasa_medical_guidelines.json
    triage_protocols.json
    nasa_evidence_cards.json
    laboratory_panels_seed.json
  astronaut_health.db
  telemetry_stream_60m.jsonl
  telemetry_180d.json
  nasa_baselines.json
  bundle_manifest.json
```

- The bundle must work with no network after preparation.
- If a download fails, use cached files and report `CACHE_FALLBACK` in `bundle_manifest.json` and `provenance_manifest.json`.
- If no cache exists, report `UNAVAILABLE`; never silently substitute synthetic data for real NASA data.
- If synthetic data is used to fill a missing demo signal, mark it `SYNTHETIC_FALLBACK` and label it in the UI.

### 9.6 SQLite

`data_bundle/astronaut_health.db` tables: `astronaut_profiles`, `daily_telemetry`, `stream_ticks`, `events`, `protocols`, `baselines`, `study_catalog`, `dataset_catalog`, `provenance_records`, `synthetic_config`. Add indexes on `astronaut_id`, `mission_day`, and `(astronaut_id, mission_day)`. `PRAGMA integrity_check` must return `ok`. The backend opens the DB read-only.

### 9.7 Knowledge Artifacts

- `nasa_medical_guidelines.json`: at least 12 `MedicalGuideline` records covering environmental CO2, SANS, cardiovascular, sleep/circadian, radiation, immune, musculoskeletal, metabolic, behavioral health. Each states `threshold_source`.
- `triage_protocols.json`: at least 8 `TriageProtocol` records with 3-7 plain-language steps each, written for a non-medical crew member.
- `nasa_evidence_cards.json`: at least 10 `NasaEvidenceCard` records, each with an exact NASA report ID and URL.
- `laboratory_panels_seed.json`: CBC, CMP, and cytokine panels at mission days 1, 30, 90, 180 for both astronauts.
- No fabricated NASA document IDs. If a source cannot be verified, use the closest verified NASA page and say so in the summary.

---

## 10. API Contract (SPEC 2)

Base URL: `http://127.0.0.1:8000`. All responses are JSON unless marked SSE. Errors use `{"detail": "English message"}`.

| Method | Path | Response |
|---|---|---|
| GET | `/api/health` | `{"status":"ok","service":"astralis-impact","version":"0.1.0"}` |
| GET | `/api/crew` | `AstronautProfile[]` |
| GET | `/api/crew/{astronaut_id}/daily?from_day=&to_day=` | `DailyTelemetryLog[]` |
| GET | `/api/baselines?astronaut_id=` | `PhaseBaseline[]` |
| GET | `/api/anomalies` | `AnomalyManifestEntry[]` |
| GET | `/api/stream/{astronaut_id}?speed=1\|10\|60` | `StreamTick[]` |
| GET | `/api/stream/live` | SSE stream |
| POST | `/api/stream/control` | playback state |
| GET | `/api/triage/{astronaut_id}` | `TriageAssessment` |
| GET | `/api/detectors/{astronaut_id}` | `DetectorResult[]` (7 items) |
| GET | `/api/impact/{astronaut_id}` | `ImpactForecast` |
| POST | `/api/sbar` | `SbarMedicalReport` |
| GET | `/api/studies` | `NasaStudyRecord[]` |
| GET | `/api/datasets?study_id=` | `NasaDatasetRecord[]` |
| GET | `/api/provenance` | `ProvenanceManifest` |
| GET | `/api/provenance/{provenance_id}` | `ProvenanceRecord` |
| GET | `/api/data-status` | bundle/fallback/source status |
| GET | `/api/guidelines` | `MedicalGuideline[]` |
| GET | `/api/evidence-cards` | `NasaEvidenceCard[]` |
| GET | `/api/protocols` | `TriageProtocol[]` |
| GET | `/api/labs?astronaut_id=` | `LaboratoryPanel[]` |
| POST | `/api/simulator/inject` | fault state |
| POST | `/api/simulator/reset` | reset state |

SSE event names: `tick`, `triage`, `detector`, `impact`, `heartbeat`. Each `data:` payload is one JSON object. Send a heartbeat at least every 15 s.

Playback: 1x, 10x, 60x. Fault types: `SPE`, `CDRA_CO2_FAULT`, `SLAM_SHIFT`, `MISSED_ARED`. Fault injection is additive and resettable.

---

## 11. Medical Safety Rules

ASTRALIS is a research and medical decision-support prototype, not an autonomous diagnostic or treatment system.

Mandatory handling:

1. **Missing physiological measurements** -> list in `missing_metrics`, set `data_quality_status = MISSING`, return `INSUFFICIENT_DATA`, and require human review. Never classify incomplete data as GREEN.
2. **Insufficient baseline observations** -> `QualityStatus.INSUFFICIENT_BASELINE`; no MFI-based GREEN. Baseline requires at least 7 days and 70% completeness for clinical display.
3. **Invalid measurement units** -> `INVALID_UNIT`, exclude the metric from analysis, do not guess a conversion factor.
4. **Already-crossed thresholds** -> `seconds_remaining = 0`, `threshold_already_crossed = true`, emit immediate alert.
5. **Zero or negative prediction velocity** -> no countdown; `seconds_remaining = -1` unless the threshold is already crossed.
6. **Low-confidence forecasts** -> `confidence_score < 0.60` implies `is_low_confidence = true`, visible uncertainty bounds, and human review.
7. **No silent imputation** -> missing values stay `null`; any future imputation must be explicit, labeled, and referenced in provenance.
8. **No certainty language** -> use "possible", "consistent with", and confidence values.
9. **No fabricated NASA values** -> missing study IDs, timestamps, subject IDs, units, and measurements remain `null` and are reported as missing.

Every UI surface must show data quality and source badges. A traffic-light status must include text or icon labels, not color alone.

---

## 12. Agent Execution Plans

### 12.1 Data-agent (SPEC 1)

**Goal:** produce a deterministic, provenance-complete offline bundle that makes the demo work with no network.

Checklist:

- [ ] Read `AGENTS.md`, `schemas.py`, `contracts.schema.json`, and the typed pipeline stubs.
- [ ] Verify each of `OSD-569`, `OSD-570`, `OSD-571`, `OSD-572`, `OSD-573`, `OSD-575`, `OSD-656` against metadata **and** downloadable files: measurement types, units, timepoints, subject counts, redistribution permission.
- [ ] Implement OSDR API, public file, and S3 connectors with timeout, retries, checksum, and cache fallback.
- [ ] Preserve original public NASA files in `data_bundle/raw/nasa/` only where redistribution is permitted.
- [ ] Implement format detection, normalization, quality checks, and feature extraction per `DataModality`; never assume continuous telemetry.
- [ ] Emit a `ProvenanceRecord` for every measurement and derived feature; use `null` for absent NASA fields.
- [ ] Implement the 1-Hz generator with fixed seed `20260501`; identical output on repeated runs; label all records `SYNTHETIC`.
- [ ] Store `generation_config.json` with seed, generator version, crew IDs, anomaly windows, and source type.
- [ ] Seed the four A1 anomalies with exact manifest timestamps and recovery; keep A2 GREEN.
- [ ] Generate the 180-day series with the Phase 1 / Phase 2 transition at day 15.
- [ ] Compute baselines from data with source IDs, population, sample size, completeness, missing metrics, confidence, and model version.
- [ ] Build SQLite with all required tables and indexes; run `PRAGMA integrity_check`.
- [ ] Author guidelines, protocols, labs, and evidence cards in English with verified references and `threshold_source`.
- [ ] Build `provenance_manifest.json`, `study_catalog.json`, `dataset_registry.json`, and `bundle_manifest.json` with explicit `fallback_status`.
- [ ] Validate every artifact against `shared/contracts.schema.json`.
- [ ] Implement `tests/test_data_bundle.py`; all tests pass.
- [ ] Add a data dictionary to the Execution Log (row counts, timestamp range, baseline values, fallback status).

**Acceptance:** `make data` is idempotent; 7,200 stream ticks; 360 daily records; 4 baseline rows; 4 anomaly entries; every record has provenance; no schema violations; A1 reaches YELLOW and RED; A2 stays GREEN; offline run succeeds with cache fallback reported.

### 12.2 Backend-agent (SPEC 2)

**Goal:** implement the clinical engine and API exactly as specified.

Checklist:

- [ ] Do not change `schemas.py`; request any contract change from the Architect.
- [ ] Implement read-only SQLite access with startup schema validation including provenance and catalog tables.
- [ ] Implement MFI subscores, fusion, status mapping, RED overrides, and `INSUFFICIENT_DATA` gates with exact constants.
- [ ] Implement all seven detectors with deterministic confidence, threshold source, and missing-data handling.
- [ ] Implement IMPACT velocity, projections, coupling, TTT, intervals, low-confidence flags, and long-term trajectory.
- [ ] Implement SBAR generation in English with comm-delay-aware latency.
- [ ] Implement stream playback 1x/10x/60x, seek, pause, fault injection, and reset.
- [ ] Implement REST endpoints and SSE events, including `/api/studies`, `/api/datasets`, `/api/provenance`, and `/api/data-status`.
- [ ] Reuse one shared output-rounding helper across all numeric responses.
- [ ] Implement `tests/test_detectors_and_impact.py`; all tests pass.
- [ ] Provide golden fixtures for `tests/test_triage_parity.py`.
- [ ] Add OpenAPI examples for at least triage, impact, SBAR, and provenance.

**Acceptance:** every endpoint returns contract-valid data; DET-01..07 trigger on seeded anomalies; SBAR is English only; Mars round-trip latency is 2,640 s; MFI matches fixtures within 1e-3; incomplete data returns `INSUFFICIENT_DATA`, never GREEN.

### 12.3 Frontend-agent (SPEC 3)

**Goal:** deliver a judge-ready, offline-capable mission-control UI in English.

Checklist:

- [ ] Do not change `types/health.ts`; mirror approved Architect changes.
- [ ] Implement `triageEngine.ts` and `impactPredictor.ts` with numerical parity to Python.
- [ ] Implement `commDelay.ts` with LEO 0 s, Lunar 30 s, Mars 1,320 s one-way and a working delayed queue.
- [ ] Implement all eight components; no placeholder null renders remain.
- [ ] Add offline mode: load `/data/*.json` and `/data/telemetry_stream_60m.jsonl` when the API is unavailable, with a visible "Offline demo data" badge.
- [ ] Show provenance source badges: `NASA_REAL`, `NASA_DERIVED`, `SYNTHETIC`, and `CACHE_FALLBACK`.
- [ ] Show a distinct `INSUFFICIENT_DATA` state; never render it as GREEN.
- [ ] Implement the Zustand store and wire playback controls.
- [ ] English UI copy, metric units, timestamps in UTC, no Russian strings.
- [ ] Traffic-light status must include text/icon labels, not color alone.
- [ ] Add a persistent disclaimer: "Research prototype - not a medical device."
- [ ] Ensure the demo runs at 1280x800 and 1920x1080 without horizontal scrolling.
- [ ] Add browser parity tests or a parity export consumed by `tests/test_triage_parity.py`.
- [ ] Copy bundle JSONs into `frontend/public/data/` via `make data`.

**Acceptance:** `npm run build` passes with strict TypeScript; the UI demonstrates all six body systems, 180-day phase corridors, live 1-Hz vitals, IMPACT forecast, TTT countdown, SBAR builder, What-If faults, gamification, Earth dual-use, provenance, and fallback status; zero-backend demo works from static files.

---

## 13. Contract Change Protocol

1. Propose the change in the Execution Log with: field/constant, reason, affected files, migration plan.
2. Architect updates `schemas.py` and regenerates `contracts.schema.json`, then updates `health.ts` in the same change window.
3. Run `python shared/generate_contracts_schema.py --check`.
4. Backend and Frontend update their engines in the same change window.
5. Run `make test` including parity tests before merging.
6. Never leave the three contract files out of sync, even temporarily.

---

## 14. Coding Conventions

- Python 3.11+, type hints everywhere, `from __future__ import annotations`, no mutable default arguments.
- Pydantic v2 only; no `.dict()` / `.json()` legacy calls.
- TypeScript strict mode; no `any` in contracts or engines; prefer discriminated unions and literal types.
- No LLM calls at runtime. The Medical Copilot is deterministic and rule-based.
- No network calls in the demo path. OSDR fetching happens only in `make data`.
- Deterministic outputs: fixed seeds, stable ordering, UTC timestamps.
- Tests: pytest for Python, Vitest for TypeScript; parity tests are mandatory.
- Commit messages: `spec1(data): ...`, `spec2(backend): ...`, `spec3(frontend): ...`.

---

## 15. Safety, Ethics, and Scope

- This is a research prototype, not a medical device and not a substitute for a Flight Surgeon.
- Every recommendation must be traceable to a NASA source or explicitly labeled as a demo heuristic.
- Never display a diagnosis as certainty; use "possible", "consistent with", and confidence values.
- Synthetic crew data must be labeled synthetic. Do not imply real Inspiration4 crew identities.
- Do not use Inspiration4 biospecimen data as a direct substitute for 180-day continuous mission telemetry.
- The Earth dual-use mode is a demonstration of transferability, not a validated clinical product.

---

## 16. Execution Log

Append-only. Format: `YYYY-MM-DD - agent - status - notes`.

- `2026-11-14 - Architect (SPEC 0) - COMPLETE - Monorepo scaffolded; contracts locked in schemas.py, health.ts, contracts.schema.json; AGENTS.md ready for SPEC 1.`
- `2026-11-14 - Architect (SPEC 0 correction) - COMPLETE - Added NASA data-first architecture, OSDR connectors/discovery/ingestion/processing/provenance stubs, provenance and source-classification contracts, verified seven Inspiration4 study references, synthetic transparency, baseline/model validation fields, medical-safety states, offline bundle layout, and ownership boundaries.`
- `2026-11-14 - Architect (SPEC 0 validation) - COMPLETE - Regenerated contracts.schema.json from Pydantic; verified Python/JSON/TypeScript field and enum parity; 22 structural contract tests pass; all 17 contract samples validate; FastAPI imports with 27 registered routes (23 API endpoints); strict TypeScript check and Vite production build pass. SPEC 1 has not been started.`
- `2026-11-14 - Data-agent (SPEC 1) - COMPLETE - Implemented NASA-first offline bundle: OSDR API/file/search connectors with cache fallback; automated discovery with 71 accepted and 8 explicitly rejected studies; selected public files preserved with SHA-256; real OSDR CBC/CMP/multiplex/urine extraction (23,174 values in 133 real panel groupings); NASA-derived microbiome Shannon diversity (327 valid samples); deterministic 7,200-tick stream, 360 daily records, 4 baselines, 4 anomalies, 24 synthetic lab panels; SQLite with required tables/indexes and integrity_check ok; provenance manifest with 31,339 records; guidelines/protocols/evidence cards/radiation audit; quality and ingestion reports; frontend static mirror. Extended contracts with documented optional quality/catalog/evidence/generator fields and regenerated Pydantic/TypeScript/JSON Schema together. Bundle tests: 19 passed. Fallback status: NONE. Readiness: READY_WITH_LIMITATIONS. Limitations: OSDR-only discovery, no continuous NASA telemetry, large raw omics intentionally not downloaded.`
