# Simulation API

**Owner:** Simulation Agent  
**Consumer:** Backend Agent

The simulation engine is a Python package. It does not expose HTTP endpoints.

---

## 1. Minimal integration

```python
from simulation_engine import SimulationController

controller = SimulationController()
controller.start()
controller.advance(3600)

status = controller.get_state()
ticks = controller.stream_ticks("A1")
daily = controller.daily_logs("A1")
events = controller.events()
```

---

## 2. Control operations

| Method | Purpose |
| --- | --- |
| `create_mission()` | Reset to initial mission state. |
| `start()` | Start simulation. |
| `pause()` | Pause simulation. |
| `resume()` | Resume simulation. |
| `stop()` | Stop simulation. |
| `reset()` | Reset all mission state. |
| `step()` | Advance one internal step. |
| `advance(seconds)` | Advance mission time. |
| `set_speed(speed)` | Set live simulation speed. |
| `get_state()` | Return `SimulationStatus`. |
| `get_astronaut_state(id)` | Return astronaut state dictionary. |
| `get_environment_state()` | Return environment state dictionary. |
| `inject_scenario(id)` | Start a scenario. |
| `terminate_scenario(id)` | Terminate an active scenario. |
| `apply_countermeasure(type)` | Apply ARED, aerobic exercise, sleep, or environmental correction. |
| `run_what_if(...)` | Run an isolated What-If experiment. |
| `export_telemetry(...)` | Export JSON, JSONL, or CSV. |
| `save_checkpoint(path)` | Save simulation state. |
| `load_checkpoint(path)` | Restore simulation state. |

---

## 3. Contracts

### StreamTick

The engine emits existing shared `StreamTick` contracts from `backend/app/schemas.py`.

### DailyTelemetryLog

The engine emits existing shared `DailyTelemetryLog` contracts.

### SimulationEvent

`SimulationEvent` is an additive internal contract:

- `event_id`
- `timestamp`
- `mission_time_seconds`
- `mission_day`
- `astronaut_id`
- `event_type`
- `scenario_id`
- `severity`
- `description`
- `affected_systems`
- `provenance`

If Backend Agent needs this in the shared contract, Architect must update Pydantic, TypeScript, and JSON Schema together.

### SimulationStatus

`SimulationStatus` includes:

- `mission_status`
- `mission_time_seconds`
- `mission_day`
- `mission_phase`
- `simulation_speed`
- `active_scenarios`
- `active_astronauts`
- `current_model_version`
- `random_seed`
- `internal_step_seconds`
- `output_step_seconds`
- `source_type`

---

## 4. What-If integration

```python
from simulation_engine.what_if import WhatIfModification

result = controller.run_what_if(
    WhatIfModification(
        ppco2_target_mmhg=5.0,
        sleep_duration_delta_h=-2.0,
    ),
    duration_seconds=3600,
    experiment_id="CO2_SLEEP_EXPERIMENT",
)
```

The baseline mission is not mutated.

---

## 5. Checkpoints

```python
controller.save_checkpoint("simulation_checkpoints/checkpoint.json")
controller.load_checkpoint("simulation_checkpoints/checkpoint.json")
```

---

## 6. Telemetry export

```python
controller.export_telemetry(
    format="jsonl",
    directory="simulation_exports",
)
```

Supported formats:

- `json`
- `jsonl`
- `csv`
- `all`

---

## 7. Backend boundary

Backend Agent should use the simulation engine only to obtain telemetry, events, status, checkpoints, and What-If results.

Backend Agent remains responsible for:

- API routes;
- MFI;
- detectors;
- IMPACT;
- SBAR;
- persistence;
- SSE.
