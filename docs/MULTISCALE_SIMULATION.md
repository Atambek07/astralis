# Multiscale Simulation

**Owner:** Simulation Agent

---

## 1. Time resolutions

The engine uses separate update scales:

| Process | Internal scale |
| --- | --- |
| Telemetry output | `output_step_seconds` |
| Fast physiological dynamics | `internal_step_seconds` |
| Environment dynamics | `internal_step_seconds` |
| Fatigue and cognition | internal step with slower relaxation constants |
| Fluid shift and SANS risk | internal step with day-scale relaxation |
| Musculoskeletal adaptation | internal step with day-scale relaxation |
| Sleep and countermeasures | mission-day boundary |

Default internal and output steps are 1 second.

---

## 2. Live simulation

Live mode uses 1-Hz telemetry:

```bash
python -m simulation_engine.cli \
  --duration-seconds 3600 \
  --internal-step 1.0 \
  --output-step 1.0 \
  --format jsonl
```

This generates 3,600 ticks per astronaut for a 60-minute simulation.

---

## 3. Historical simulation

Historical mode uses larger internal and output steps:

```bash
python -m simulation_engine.cli \
  --duration-seconds 15552000 \
  --internal-step 300 \
  --output-step 300 \
  --format jsonl
```

For 180 days with a 300-second step:

- internal steps: 51,840 per astronaut
- telemetry rows: 51,840 per astronaut
- daily logs: 180 per astronaut

This avoids 15,552,000 full 1-Hz integration steps per astronaut.

---

## 4. Simulation speed

Speed controls mission-time progression in live mode. It does not distort equations.

Supported demo speeds:

- 1x
- 10x
- 60x
- 300x

Custom positive speeds are supported through `set_speed`.

---

## 5. Performance strategy

Performance is achieved by:

- larger internal steps in historical mode;
- telemetry output sampling;
- pure-Python scalar state updates;
- no GPU requirement;
- per-astronaut bounded state vectors.

---

## 6. Numerical stability

The engine uses:

- explicit Euler relaxation for most states;
- exponential relaxation;
- Ornstein-Uhlenbeck noise;
- validation-bound clamping.

Numerical tests check that:

- mission time never decreases;
- cumulative radiation never decreases;
- VO2max remains nonnegative;
- physiological values stay in validation bounds;
- 180-day simulation completes.
