# ASTRALIS + IMPACT

**Autonomous Space Triage & Resilience Analytics + Integrated Medical Predictive Analytics & Countermeasure Trajectory**

NASA Space Apps Challenge 2026 — *Create Health Monitoring Software for Astronauts on Space Missions*

ASTRALIS + IMPACT is an offline-first, research-grade mission-control prototype for astronaut health monitoring. It combines phase-aware triage, seven NASA anomaly detectors, predictive Time-to-Threshold alerts, long-term countermeasure trajectories, SBAR handoff, and a provenance-complete data layer.

> Research prototype — not a medical device. It does not diagnose or treat, and it does not replace a Flight Surgeon.

---

## 1. What Is Implemented in SPEC 0

This repository is the architecture and contract baseline for the later agents:

- monorepo structure for data pipeline, backend, frontend, shared contracts, and tests;
- canonical `StreamTick`, `DailyTelemetryLog`, `TriageAssessment`, `ImpactForecast`, `SbarMedicalReport`, provenance, NASA catalog, baseline, detector, and knowledge contracts;
- typed Python, TypeScript, and JSON Schema stubs with Russian source comments and English data/UI strings;
- FastAPI route skeleton (501 responses) for the planned SPEC 2 API;
- deterministic numerical specification for MFI, IMPACT, TTT, baselines, and safety gates;
- NASA-first data architecture with OSDR discovery, ingestion, validation, normalization, feature extraction, and provenance modules.

Business logic and the full UI are intentionally **not** implemented yet. SPEC 1 is the next phase.

---

## 1A. What Is Implemented in SPEC 1

SPEC 1 now builds the scientific, traceable offline data foundation:

- automated OSDR discovery, transparent 100-point ranking, and explicit rejection records;- verification of all seven Inspiration4 studies plus public file indexes;
- selected small public NASA files preserved under `data_bundle/raw/nasa/` with SHA-256 and source URLs;
- real OSDR laboratory extraction from CBC, CMP, multiplex, and urine panels;
- NASA-derived species-level microbiome Shannon diversity from OSD-572;
- deterministic synthetic 1-Hz stream, 180-day series, anomaly scenarios, and lab panels;
- Phase 1 and Phase 2 baselines computed from the daily records;
- SQLite, provenance manifest, study catalog, dataset registry, quality/ingestion reports, and frontend static mirror;
- schema validation for every contract-bearing JSON artifact;
- explicit `NONE`/`CACHE_FALLBACK`/`SYNTHETIC_FALLBACK`/`UNAVAILABLE` reporting.

SPEC 2 business logic and SPEC 3 UI are still not implemented.

---

## 2. Architecture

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

```text
astralis/
  shared/                 canonical JSON Schema + schema generator
  data_pipeline/          NASA connectors, discovery, ingestion, processing, provenance
  data_bundle/            generated offline artifacts (raw/processed/synthetic/clinical)
  backend/app/            FastAPI, SQLite access, MFI, detectors, IMPACT, SBAR
  frontend/               React + Vite + TypeScript mission-control UI
  tests/                  contract, data-bundle, detector/impact, and parity tests
```

### 2.1 NASA-First Data Sources

The primary scientific source is the **NASA Open Science Data Repository (OSDR)**:

- OSDR REST API;
- OSDR public file endpoints;
- public OSDR AWS S3 resources (bucket/prefix must be resolved from metadata or environment, never guessed);
- biological and physiological datasets;
- environmental and radiation datasets;
- ISS, Inspiration4, human spaceflight, and ground-based analog studies.

Not every dataset is continuous telemetry. Each dataset receives a `DataModality` such as `CONTINUOUS_TELEMETRY`, `DAILY_AGGREGATE`, `LAB_PANEL`, `OMICS`, `MICROBIOME`, `ENVIRONMENTAL`, `RADIATION`, `QUESTIONNAIRE`, `IMAGING`, or `OTHER`.

### 2.2 Verified Inspiration4 References

The following OSDR accessions were checked against live metadata on **2026-11-14** using `/osdr/data/osd/meta/<number>` (the numeric path is required):

| Study | Scope |
|---|---|
| `OSD-569` | Whole blood RNA-seq, epitranscriptome, WGS, clonal hematopoiesis, CBC |
| `OSD-570` | PBMC snRNA-seq, snATAC-seq, T-cell and B-cell repertoire |
| `OSD-571` | Plasma proteomics, EVPs, metabolomics, cfDNA and cfRNA |
| `OSD-572` | Crew oral, nasal, and skin microbiome swabs |
| `OSD-573` | Dragon capsule surface microbiome swabs |
| `OSD-575` | Serum metabolic panel and immune/cardiac cytokine arrays |
| `OSD-656` | Urine inflammation panel (NULISAseq multiplex) |

Metadata verification is not file-level verification. The pipeline keeps `continuous_telemetry_available = null` until actual files, measurement types, units, and collection timepoints are inspected. These are pre/post-flight biospecimen studies from a 3-day mission, not 180-day continuous mission telemetry. They must not be used as a substitute for continuous physiology.

---

## 3. Data Provenance

Every measurement and every derived feature must preserve provenance. Source classification is mandatory:

| Source type | Meaning |
|---|---|
| `NASA_REAL` | published NASA/OSDR measurement or metadata |
| `NASA_DERIVED` | calculation or transformation over real NASA data |
| `SYNTHETIC` | generated by this project |

The shared `ProvenanceRecord` contains:

```text
provenance_id, source_type, nasa_study_id, nasa_dataset_id, source_file,
source_url, publication_reference, subject_id, collection_timepoint,
measurement_timestamp, measurement_unit, original_value, normalized_value,
processing_method, quality_status, metric_key, fallback_status,
derived_from, source_verified_utc, notes
```

Rules:

- missing timestamps, subject IDs, study IDs, units, and values stay `null`;
- original NASA values remain separate from processed values;
- synthetic data never uses real NASA study or subject identifiers;
- every data-bearing and derived contract references `provenance_ids`; raw measurement records also carry a direct `source_type` label;
- `data_bundle/raw/nasa/`, `processed/`, `provenance/`, `synthetic/`, and `clinical/` are kept separate.

---

## 4. Canonical Contracts

The three contract files must stay identical:

1. `backend/app/schemas.py` — Pydantic v2 source of truth;
2. `frontend/src/types/health.ts` — TypeScript mirror;
3. `shared/contracts.schema.json` — generated JSON Schema Draft 2020-12.

Regenerate and check the schema:

```bash
python shared/generate_contracts_schema.py
python shared/generate_contracts_schema.py --check
```

Contract highlights:

- `TriageStatus` includes `INSUFFICIENT_DATA`, so incomplete data cannot silently become GREEN.
- `PhaseBaseline` carries `baseline_source_ids`, `baseline_population`, `baseline_sample_size`, `data_completeness_pct`, `missing_metrics`, `confidence_score`, `model_version`, and `threshold_source`.
- `TriageAssessment` and `ImpactForecast` carry completeness, confidence, missing metrics, model version, and human-review flags.
- short- and long-term predictions carry prediction lower/upper bounds.
- `TimeToThresholdAlert` carries threshold provenance, already-crossed state, velocity, confidence, and bounds.
- `NasaStudyRecord` and `NasaDatasetRecord` carry verification status, modality, units, counts, and continuous-telemetry status.

Threshold provenance is explicit:

| Value | Meaning |
|---|---|
| `NASA_PUBLISHED` | published NASA requirement, flight rule, or standard |
| `RESEARCH_REFERENCE` | peer-reviewed or HRP/OSDR-derived reference |
| `EXPERIMENTAL` | limited experimental or analog calibration |
| `PROJECT_SIMULATION` | demo-grade project heuristic |

---

## 5. Simulation and Synthetic Transparency

The demo crew is fictional:

| ID | Role | Control |
|---|---|---|
| `A1` | Commander | No |
| `A2` | Mission Specialist | Yes |

- Seed: `20260501`.
- 60-minute, 1-Hz stream: 3,600 ticks per astronaut, 7,200 total.
- 180 daily records per astronaut: 360 total.
- Four A1 anomaly windows: DET-01/02 at minutes 8-18, DET-03 at 22-32, DET-05 at 36-46, DET-06 at 48-56.
- A2 is a healthy control and must stay GREEN.
- All generated records are `SYNTHETIC`; seed and generation configuration are stored in `data_bundle/synthetic/generation_config.json`.
- Generated astronauts are not real NASA crew members and must never be presented as such.

The 60-minute stream starts at `2026-05-01T08:00:00Z`, `mission_day = 10`, phase `PHASE_1_ACUTE_ADAPTATION`. The 180-day series uses Phase 1 days 1-14 and Phase 2 days 15-180.

---

## 6. Clinical Engines

### 6.1 MFI

The Multi-Signal Fusion Index combines heart rate, HRV, PVT-B, sleep efficiency, and cabin CO2 with phase-specific baselines. Locked status thresholds are:

| Condition | Status |
|---|---|
| `MFI < 35` | GREEN |
| `35 <= MFI < 60` | YELLOW |
| `MFI >= 60` | RED |
| Missing required data, insufficient baseline, or low confidence | INSUFFICIENT_DATA |

Hard RED overrides: cabin ppCO2 >= 7.6 mmHg, SpO2 < 92%, HR > 130 bpm, radiation dose rate >= 1.0 mSv/h, orthostatic presyncope, or SANS edema.

### 6.2 Detectors

Seven deterministic detectors cover hypercapnia, the hypercapnic neurocognitive triad, SANS, orthostatic intolerance, circadian slam-shift, acute radiation/GCR, and cardiorespiratory deconditioning with metabolic RQ.

Each detector returns an English summary, NASA references, threshold source, data completeness, model version, and provenance IDs.

### 6.3 IMPACT

IMPACT provides:

- damped rolling velocity over the last 60 seconds;
- +5/+15/+30-minute projections with cross-system CO2 coupling;
- Time-to-Threshold countdowns with already-crossed and low-confidence handling;
- +7/+30/+90-day VO2max, radiation-budget, and SANS trajectories;
- prediction intervals and explicit missing-data states.

### 6.4 SBAR

SBAR reports contain Situation, Background, Assessment, and Recommendation in English, with the attached telemetry snapshot, NASA citations, model version, and provenance. Communication delay profiles are LEO (0 s), Lunar (30 s one-way), and Mars (1,320 s one-way; 2,640 s round trip).

---

## 7. Safety Rules

1. Incomplete data returns `INSUFFICIENT_DATA`; it is never automatically GREEN.
2. A baseline needs at least 7 days and 70% completeness for clinical display.
3. Invalid units produce `INVALID_UNIT`; the value is excluded, not guessed.
4. Already-crossed thresholds emit `seconds_remaining = 0` and an immediate alert.
5. Zero or negative velocity does not invent a countdown.
6. Confidence below `0.60` is low-confidence and requires human review.
7. Missing values remain `null`; any imputation must be explicit and provenance-linked.
8. Synthetic data is labeled in the UI and in every serialized record.
9. The UI shows text/icon labels in addition to traffic-light colors.
10. The prototype never presents a diagnosis as certainty.

---

## 8. Offline Bundle

After preparation, the demo must run with no network:

```bash
make setup
make data
make backend
make frontend
```

`make data` runs `python -m data_pipeline.build_offline_bundle`, which also refreshes the static mirror under `frontend/public/data/`. To rebuild from cached OSDR metadata without network:

```bash
ASTRALIS_OFFLINE_DATA=1 python -m data_pipeline.build_offline_bundle
```

`data_bundle/` preserves:

- selected original public NASA files with checksums (`raw/nasa/`);
- real processed lab and microbiome derivatives (`processed/`);
- provenance manifest, study catalog, dataset registry, data dictionary, and publications (`provenance/`);
- baselines;
- synthetic demo scenarios and generation configuration (`synthetic/`);
- NASA evidence cards, guidelines, protocols, and synthetic lab panels (`clinical/`);
- SQLite, stream, daily series, anomaly manifest, and bundle manifest;
- download, ingestion, and quality reports (`manifests/`).

Fallback behavior is explicit:

- download failure with cache -> `CACHE_FALLBACK`;
- no cache -> `UNAVAILABLE`;
- synthetic fill for a missing demo signal -> `SYNTHETIC_FALLBACK`.

The UI and API must report the fallback status rather than silently substituting data.

---

## 9. API Surface

The SPEC 0 FastAPI skeleton registers the planned routes, including:

```text
GET  /api/health
GET  /api/crew
GET  /api/crew/{astronaut_id}/daily
GET  /api/baselines
GET  /api/anomalies
GET  /api/stream/{astronaut_id}
GET  /api/stream/live
POST /api/stream/control
GET  /api/triage/{astronaut_id}
GET  /api/detectors/{astronaut_id}
GET  /api/impact/{astronaut_id}
POST /api/sbar
GET  /api/studies
GET  /api/datasets
GET  /api/provenance
GET  /api/provenance/{provenance_id}
GET  /api/data-status
GET  /api/guidelines
GET  /api/evidence-cards
GET  /api/protocols
GET  /api/labs
POST /api/simulator/inject
POST /api/simulator/reset
```

All routes currently return `501` until SPEC 2.

---

## 10. Development

```bash
# Backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt -r data_pipeline/requirements.txt

# Frontend
cd frontend
npm install
npm run dev

# Tests
pytest -q
```

Useful Make targets: `setup`, `data`, `backend`, `frontend`, `simulate`, `test`, `dev`.

### Simulation engine

Run the 60-minute simulation demonstration:

```bash
make simulate
```

Equivalent direct command:

```bash
python -m simulation_engine.cli \
  --duration-seconds 3600 \
  --internal-step 1.0 \
  --output-step 1.0 \
  --export-dir simulation_exports \
  --format jsonl \
  --summary
```

Generate a 180-day historical simulation:

```bash
python -m simulation_engine.cli \
  --duration-seconds 15552000 \
  --internal-step 300 \
  --output-step 300 \
  --format jsonl \
  --summary
```

Documentation:

- `docs/SIMULATION_ENGINE_AUDIT.md`
- `docs/SIMULATION_ENGINE_ARCHITECTURE.md`
- `docs/PHYSIOLOGICAL_MODELS.md`
- `docs/MULTISCALE_SIMULATION.md`
- `docs/SCENARIO_CATALOG.md`
- `docs/COUNTERMEASURE_MODELS.md`
- `docs/SIMULATION_VALIDATION.md`
- `docs/SIMULATION_API.md`
- `docs/SIMULATION_DEMO.md`
- `docs/SIMULATION_ENGINE_FINAL_REPORT.md`

---

## 11. Validation Status

- JSON Schema Draft 2020-12: valid.
- Pydantic <-> JSON Schema fields: exact for all 17 contracts.
- TypeScript <-> Python fields and enum values: exact (structural parity test).
- 17 representative contract samples: valid.
- FastAPI import: successful; 27 registered routes (23 `/api` endpoints plus docs/openapi).
- Python modules: compile cleanly.
- TypeScript: strict `tsc --noEmit` passes; `vite build` succeeds.
- SPEC 1 bundle tests: 19 passing tests in `tests/test_data_bundle.py`.
- Current bundle: 7,200 stream ticks; 360 daily records; 4 baselines; 4 anomalies; 23,174 real lab values in 133 real panel groupings; 31,339 provenance records; `fallback_status = NONE`; no schema validation errors.
- SPEC 1 readiness: `READY_WITH_LIMITATIONS` (see `data_bundle/manifests/spec1_readiness_report.json`).
- Frontend test runner: configured with `--passWithNoTests` until SPEC 3 adds browser tests.

Frontend dependencies are installed. Re-run `npm install` in `frontend/` only after dependency changes.

---

## 12. Limitations and Risks

- SPEC 2 and SPEC 3 are not implemented in this repository state.
- Inspiration4 studies are molecular/lab datasets, not continuous mission telemetry; `continuous_telemetry_available` remains `null` in metadata-level study records.
- The selected NASA evidence contains no continuous physiological telemetry; all physiological stream and daily values are explicitly `SYNTHETIC`.
- Discovery is OSDR-only. Non-OSDR repositories such as GEO, LTSA, and TechPort were not searched in this run.
- Large raw omics files (FASTQ/BAM/video/raw matrices) were intentionally not downloaded.
- OSD-977, OSD-968, OSD-898, and OSD-989 were inspected and rejected as DET-06 radiation evidence; supporting radiation evidence uses OSD-73, OSD-410, OSD-896, and OSD-897 instead.
- The MFI, IMPACT, SANS, and radiation-budget thresholds are demo configuration, not individualized clinical limits.
- Some real OSDR laboratory values have unknown or nonstandard units; they are flagged rather than converted.
- The backend and frontend engines must still prove numerical parity with golden fixtures.
- Offline operation depends on a successfully prepared bundle and reported cache/fallback status.

---

## 13. License and Data Use

NASA OSDR data remains subject to NASA and study-specific terms. Original files are preserved only when redistribution is permitted; otherwise the bundle stores provenance and processed derivatives with source links. Synthetic records are original project data and are always labeled `SYNTHETIC`.
