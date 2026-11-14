# Simulation Validation

**Owner:** Simulation Agent

---

## 1. Validation status

The simulation engine is validated for numerical stability, reproducibility, and contract compatibility. It is **not** clinically validated.

Automated tests live in:

```text
tests/test_simulation_engine.py
```

---

## 2. Numerical validation

Tests check:

- 60-minute simulation generates 3,600 ticks per astronaut.
- Same seed produces identical telemetry.
- Mission time cannot move backward.
- Cumulative radiation never decreases.
- Physiological states remain bounded.
- 180-day simulation completes.
- Checkpoint save/load restores state.
- What-If experiments do not mutate the baseline mission.

---

## 3. Physiological plausibility

The model enforces validation bounds for:

- HR
- HRV RMSSD
- SpO2
- systolic and diastolic pressure
- temperature
- respiratory rate
- ppCO2
- radiation dose rate
- fluid shift index
- IOP
- VO2max
- cumulative radiation

Scenario effects are gradual and bounded. A1 and A2 have separate profiles and do not produce identical trajectories.

---

## 4. Evidence comparison

The model does not claim NASA calibration. Published evidence is used only for directional relationships and plausible ranges.

Examples:

- Elevated CO2 is associated with degraded cognitive performance and autonomic changes.
- Sleep loss is associated with slower PVT performance.
- Microgravity is associated with headward fluid shift.
- Missed exercise is associated with deconditioning.

These relationships are modeled as engineering assumptions with documented direction and magnitude.

---

## 5. Limitations

- No continuous NASA astronaut telemetry was used for calibration.
- Model parameters are not clinically validated.
- The engine does not diagnose or forecast medical events.
- Radiation biology is simplified to accumulated exposure.
- SANS-related risk is an indicator, not an intracranial-pressure model.
- What-If results are exploratory, not clinical predictions.

---

## 6. Known stability boundaries

The engine is intended for demonstration and analysis with internal steps from 1 second to 300 seconds.

Very large internal steps may reduce fidelity. Very small steps increase runtime but do not change the model structure.
