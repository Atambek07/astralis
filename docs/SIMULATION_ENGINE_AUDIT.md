# Simulation Engine Audit

**Agent:** Simulation Agent (SPEC-SIM)  
**Date:** 2026-11-14  
**Scope:** Advanced Hybrid Simulation Engine for ASTRALIS + IMPACT.  
**Status:** `COMPLETE` — core engine implemented and tested.

---

## 1. Existing architecture

The repository is a monorepo with three operational layers:

| Path | Owner | Current state |
| --- | --- | --- |
| `backend/app/schemas.py` | Architect | Canonical Pydantic v2 contracts for all telemetry and analytics records. |
| `frontend/src/types/health.ts` | Architect | TypeScript mirror of shared contracts. |
| `shared/contracts.schema.json` | Architect | Generated JSON Schema for shared contracts. |
| `data_pipeline/` | Data Agent | SPEC 1 offline bundle builder, connectors, processing, provenance, synthetic seed generation. |
| `data_bundle/` | Data Agent | Generated offline artifacts, SQLite database, NASA OSDR evidence, synthetic telemetry. |
| `backend/app/` | Backend Agent | FastAPI skeleton plus triage, detectors, IMPACT, SBAR, stream playback stubs. |
| `frontend/` | Frontend Agent | React 18 + Vite + TypeScript dashboard skeleton. |
| `tests/` | Architect and agents | Contract tests, data bundle tests, backend numerical tests. |

The current `backend/app/stream_manager.py` is only a stub. It represents future playback and fault injection but is not implemented and is owned by Backend Agent.

The data bundle already provides:

- 7,200 synthetic 1-Hz `StreamTick` records.
- 360 synthetic `DailyTelemetryLog` records.
- Phase 1 and Phase 2 baselines.
- Four seeded anomaly scenarios.
- Real OSDR laboratory values.
- Provenance and quality reports.

The simulation engine should therefore generate mission-time telemetry independently from the static bundle and expose it to Backend Agent for medical analytics.

---

## 2. Available components

### Shared contracts

The engine can reuse the following existing contracts without modifying them:

- `MissionPhase`
- `SourceType`
- `StreamTick`
- `DailyTelemetryLog`
- `ProvenanceRecord`
- `AstronautProfile`
- `AnomalyManifestEntry`
- `PhaseBaseline`

Relevant shared units:

- HR: bpm
- HRV RMSSD: ms
- SpO2: percent
- blood pressure: mmHg
- temperature: Celsius
- respiratory rate: breaths/min
- cabin ppCO2: mmHg
- radiation dose rate: mSv/h
- IOP: mmHg
- PVT reaction time: ms
- VO2max: mL/kg/min
- stress VAS: 0-100

### Existing deterministic generator

`data_pipeline/stream_generator.py` and `data_pipeline/daily_generator.py` generate deterministic seed telemetry. They are useful for comparison and offline demo data, but they are not the hybrid simulation engine because they use scripted time windows rather than coupled state-space dynamics.

### Existing numerical rules

`backend/app/triage_engine.py` already defines MFI constants. Simulation Agent must not reimplement MFI, IMPACT, or DET-01 through DET-07.

---

## 3. Missing components

The following Simulation Agent responsibilities are not present in the repository:

- Mission clock and simulation controller.
- State-space astronaut model with individual parameters.
- Coupled physiological equations.
- Environmental dynamics.
- Sleep, circadian, fatigue, and cognitive state.
- Long-duration adaptation.
- Countermeasure state effects.
- Configurable scenario lifecycle.
- What-If state snapshots.
- Checkpoint save/restore.
- Simulation event model.
- Live and historical export.
- Performance and numerical validation tests.

---

## 4. Contract compatibility

The engine will emit existing `StreamTick` and `DailyTelemetryLog` contracts exactly as defined by the Architect.

No existing shared contract has a `SimulationEvent` model. To avoid silently changing shared contracts, the simulation package will define an internal `SimulationEvent` contract that is JSON-compatible and additive. Backend Agent can later map it to the existing `events` table or request an Architect-approved shared extension.

The engine will always set:

- `source_type = SYNTHETIC`
- `mission_day` as 1-based
- `mission_phase` according to the shared rule
- ISO-8601 UTC timestamps with `Z`
- provenance IDs on every emitted record

---

## 5. Potential conflicts with Data Agent

Possible overlap:

- Static telemetry generation.
- Anomaly manifests.
- Baseline generation.
- Provenance records.

Resolution:

- Data Agent remains owner of `data_pipeline/` and `data_bundle/`.
- Simulation Agent owns `simulation_engine/` and simulation exports.
- The simulation engine may read Data Agent configuration for provenance policy but does not regenerate the offline bundle.
- Simulation outputs will be written to `simulation_exports/`, not `data_bundle/`, unless Backend and Data agents later agree on an integration path.

---

## 6. Potential conflicts with Backend Agent

Possible overlap:

- Playback speed.
- Fault injection.
- Anomaly detection.
- Forecasting.
- Event handling.

Resolution:

- Backend Agent owns API, SSE, MFI, detectors, IMPACT, SBAR, and persistence.
- Simulation Agent owns mission dynamics, physiological state, environment, scenarios, countermeasures, What-If experiments, and checkpoints.
- The backend may wrap the simulation controller but the engine will not register FastAPI routes.

---

## 7. Proposed implementation plan

1. Create `simulation_engine/` package.
2. Implement deterministic parameter profiles and configuration models.
3. Implement numerical utilities: Euler integration, bounded OU noise, clamped state transitions.
4. Implement environment engine for CO2, radiation, and disturbances.
5. Implement physiological, sleep, cognitive, adaptation, and countermeasure dynamics.
6. Implement scenarios and scenario lifecycle.
7. Implement controller, checkpoints, telemetry serialization, and export.
8. Implement What-If snapshots.
9. Add unit, integration, numerical, and performance tests.
10. Add technical documentation and demonstration guide.

---

## 8. Technical risks

| Risk | Mitigation |
| --- | --- |
| Coupled physiology can become unstable. | Bounded OU noise, clamped state transitions, integration-step tests, conservative relaxation coefficients. |
| 1-Hz simulation over 180 days is computationally expensive. | Multirate scheduler and historical mode with configurable internal step. |
| Synthetic model may look falsely clinical. | Every output is `SYNTHETIC`; documentation distinguishes evidence, derived values, assumptions, and demo parameters. |
| Shared contracts may later require extension. | No shared contract is modified without documented Architect coordination. |
| Backend may already implement playback. | Engine exposes a controller interface; backend may use or adapt it without duplicated analytics. |

---

## 9. Required integration decisions

1. Backend Agent should decide whether `simulation_exports/` is read from disk or loaded through a Python adapter.
2. If `SimulationEvent` becomes a shared contract, Architect must update Pydantic, TypeScript, and JSON Schema together.
3. Backend Agent should map scenario IDs to its detector expectations without Simulation Agent duplicating detectors.
4. Data Agent should confirm whether any simulation export should later be added to the offline bundle.

---

## 10. Proceeding

There is no blocking dependency. Implementation will proceed with the existing contracts and an additive internal event model.
