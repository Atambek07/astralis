# Simulation Engine Architecture

**Owner:** Simulation Agent  
**Status:** Implemented core framework.  
**Compatibility:** Uses existing shared contracts; no shared contract was modified.

---

## 1. Purpose

The Advanced Hybrid Simulation Engine produces mission-time physiological and environmental states for ASTRALIS astronauts. It is intentionally separate from:

- Backend medical analytics (`MFI`, `DET-01..07`, `IMPACT`, SBAR).
- Frontend visualization and controls.
- Data Agent ingestion and bundle generation.

The engine is the source of simulated physiological dynamics. Backend consumes telemetry and performs medical analysis.

---

## 2. Module map

| Module | Responsibility |
| --- | --- |
| `simulation_engine/config.py` | Pydantic configuration models and documented coefficients. |
| `simulation_engine/profiles.py` | Individual A1/A2 parameter profiles and environment defaults. |
| `simulation_engine/state.py` | Internal physiological, countermeasure, and environment state. |
| `simulation_engine/math_utils.py` | Euler, RK4, exponential relaxation, OU noise, clamping. |
| `simulation_engine/clock.py` | Mission time, mission day, mission phase, speed. |
| `simulation_engine/environment_engine.py` | Cabin ppCO2, radiation, environmental stress. |
| `simulation_engine/physiology_engine.py` | Coupled physiological dynamics. |
| `simulation_engine/countermeasure_engine.py` | ARED, aerobic exercise, sleep intervention, recovery. |
| `simulation_engine/scenarios.py` | Scenario catalog, lifecycle, and effects. |
| `simulation_engine/telemetry.py` | Contract-compatible `StreamTick` and `DailyTelemetryLog`. |
| `simulation_engine/what_if.py` | Isolated What-If experiments. |
| `simulation_engine/controller.py` | Mission control, checkpoints, events, export. |
| `simulation_engine/cli.py` | Demonstration CLI. |

---

## 3. Data flow

```text
SimulationConfig
  -> SimulationController
       -> MissionClock
       -> ScenarioEngine
       -> EnvironmentEngine
       -> PhysiologyEngine (one per astronaut)
       -> CountermeasureEngine (one per astronaut)
       -> Telemetry serialization
```

At each internal step:

1. Mission time advances.
2. Active scenarios progress and expose effects.
3. Environment state is updated using scenario targets.
4. Fast physiological variables are updated.
5. Slow adaptation and fatigue dynamics are updated.
6. States are clamped to validation bounds.
7. Daily updates run at mission-day boundaries.
8. Telemetry is emitted at the configured output step.

---

## 4. Internal state

### Astronaut state

- `physiology`
- `countermeasure`
- recent history buffer

The physiological state includes HR, HRV RMSSD, blood pressure, SpO2, respiratory rate, temperature, PVT metrics, fatigue, stress, sleep debt, fluid shift, SANS risk, IOP, VO2max, musculoskeletal condition, and radiation-related derived indicators.

### Environment state

- Cabin ppCO2
- Radiation dose rate
- Daily and cumulative radiation
- Microgravity exposure
- Environmental stress
- Exercise load
- Active disturbances
- Optional scenario targets

---

## 5. Mission lifecycle

`SimulationController` supports:

- `create_mission`
- `start`
- `pause`
- `resume`
- `stop`
- `reset`
- `step`
- `advance`
- `set_speed`
- `get_state`
- `get_astronaut_state`
- `get_environment_state`
- `inject_scenario`
- `terminate_scenario`
- `apply_countermeasure`
- `run_what_if`
- `export_telemetry`
- `save_checkpoint`
- `load_checkpoint`

Mission status values are `CREATED`, `RUNNING`, `PAUSED`, `STOPPED`, and `COMPLETED`.

---

## 6. Backend integration

The engine does not expose HTTP endpoints. Backend Agent may use the controller directly or adapt exported telemetry.

Recommended backend flow:

```python
from simulation_engine import SimulationController

controller = SimulationController()
controller.start()
controller.advance(3600)
ticks = controller.stream_ticks("A1")
daily = controller.daily_logs("A1")
events = controller.events()
```

The engine emits existing `StreamTick` and `DailyTelemetryLog` contracts. The internal `SimulationEvent` model is additive and can be mapped to backend persistence without changing shared schemas.

---

## 7. Contract boundary

The engine does not calculate:

- MFI.
- DET-01 through DET-07.
- IMPACT forecasts.
- SBAR reports.
- Frontend visualization state.

This boundary prevents duplication of Backend Agent responsibilities.
