# Simulation Demonstration Guide

**Owner:** Simulation Agent

---

## 1. Requirements

Use the project virtual environment from the repository root.

```bash
source .venv/bin/activate
```

---

## 2. Run the 60-minute live demonstration

```bash
make simulate
```

Equivalent command:

```bash
python -m simulation_engine.cli \
  --duration-seconds 3600 \
  --internal-step 1.0 \
  --output-step 1.0 \
  --export-dir simulation_exports \
  --format jsonl \
  --summary
```

Expected result:

- 3,600 ticks per astronaut;
- 7,200 total telemetry rows;
- one daily log per astronaut;
- exported JSONL files under `simulation_exports/`.

---

## 3. Run a scenario

Inject the hypercapnic cabin scenario:

```bash
python -m simulation_engine.cli \
  --duration-seconds 1800 \
  --internal-step 1.0 \
  --output-step 1.0 \
  --scenario HYPERCAPNIC_CABIN \
  --format jsonl \
  --summary
```

Inject a solar particle event:

```bash
python -m simulation_engine.cli \
  --duration-seconds 7200 \
  --internal-step 1.0 \
  --output-step 1.0 \
  --scenario SOLAR_PARTICLE_EVENT \
  --format jsonl \
  --summary
```

---

## 4. Generate a 180-day mission

Historical simulation with efficient internal stepping:

```bash
python -m simulation_engine.cli \
  --duration-seconds 15552000 \
  --internal-step 300 \
  --output-step 300 \
  --format jsonl \
  --summary
```

Expected result:

- 180 daily logs per astronaut;
- at least 50,000 sampled telemetry rows per astronaut;
- mission status `COMPLETED`.

---

## 5. Run an isolated What-If experiment

Use Python from the repository root:

```python
from simulation_engine import SimulationController
from simulation_engine.what_if import WhatIfModification

controller = SimulationController()
controller.start()

result = controller.run_what_if(
    WhatIfModification(
        ppco2_target_mmhg=5.0,
        sleep_duration_delta_h=-2.0,
    ),
    duration_seconds=3600,
    experiment_id="CO2_SLEEP_EXPERIMENT",
)

print(result.to_dict())
```

The original mission state is preserved.

---

## 6. Export telemetry

JSONL:

```python
controller.export_telemetry(format="jsonl", directory="simulation_exports")
```

CSV:

```python
controller.export_telemetry(format="csv", directory="simulation_exports")
```

All supported formats:

```python
controller.export_telemetry(format="all", directory="simulation_exports")
```

---

## 7. Save and restore a checkpoint

```python
controller.save_checkpoint("simulation_checkpoints/demo.json")
controller.load_checkpoint("simulation_checkpoints/demo.json")
```

---

## 8. Suggested live demonstration sequence

1. Initialize the controller.
2. Show A1 and A2 individual baselines.
3. Start the mission.
4. Advance the mission clock.
5. Inject `HYPERCAPNIC_CABIN`.
6. Observe ppCO2, HR, HRV, respiratory rate, and PVT.
7. Apply `ENVIRONMENTAL_CORRECTION`.
8. Observe gradual recovery.
9. Inject `NEUROCOGNITIVE_FATIGUE`.
10. Compare A1 and A2 trajectories.
11. Run a What-If experiment.
12. Export telemetry for Backend Agent.

---

## 9. Output location

Default export directory:

```text
simulation_exports/
```

Typical files:

- `telemetry_stream.jsonl`
- `telemetry_daily.jsonl`
- `telemetry_stream.csv`
