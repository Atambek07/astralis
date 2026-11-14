# Scenario Catalog

**Owner:** Simulation Agent

All scenarios are synthetic demonstration scenarios. They do not imply that real astronauts experienced the modeled events.

---

## SCENARIO 01 — HYPERCAPNIC_CABIN

| Field | Value |
| --- | --- |
| Name | Hypercapnic Cabin |
| Severity | HIGH |
| Duration | 1800 s |
| Recovery | 900 s |
| Affected systems | RESPIRATORY_ENV, NEURO_BEHAVIORAL, CARDIOVASCULAR |
| Environment effect | Gradual ppCO2 rise toward baseline + 2.2 mmHg |
| Physiology effect | Increased stress, fatigue, HR, PVT; decreased HRV |
| Recovery condition | Environmental correction or scenario completion |

Expected telemetry behavior:

- ppCO2 rises gradually;
- respiratory rate increases;
- HR rises;
- HRV decreases;
- PVT slows.

---

## SCENARIO 02 — NEUROCOGNITIVE_FATIGUE

| Field | Value |
| --- | --- |
| Name | Neurocognitive and Fatigue Anomaly |
| Severity | HIGH |
| Duration | 86,400 s |
| Recovery | 86,400 s |
| Affected systems | NEURO_BEHAVIORAL, ENDOCRINE_METABOLIC |
| Environment effect | Sleep-shift flag |
| Physiology effect | Increased sleep debt, stress, fatigue, PVT slowing |
| Recovery condition | Sleep intervention or scenario completion |

Expected telemetry behavior:

- sleep debt accumulates;
- PVT mean and slowest-10% reaction time increase;
- PVT lapses increase;
- mood/stress VAS rises.

---

## SCENARIO 03 — SANS_FLUID_SHIFT

| Field | Value |
| --- | --- |
| Name | SANS / Fluid Shift |
| Severity | MODERATE |
| Duration | 432,000 s |
| Recovery | 259,200 s |
| Affected systems | NEURO_OCULAR_SANS, CARDIOVASCULAR |
| Environment effect | None directly |
| Physiology effect | Gradual fluid shift increase and IOP increase |
| Recovery condition | Countermeasure support or scenario completion |

Expected telemetry behavior:

- fluid shift index increases;
- IOP rises;
- SANS-related risk indicator rises.

---

## SCENARIO 04 — SOLAR_PARTICLE_EVENT

| Field | Value |
| --- | --- |
| Name | Solar Particle Event |
| Severity | CRITICAL |
| Duration | 7,200 s |
| Recovery | 7,200 s |
| Affected systems | IMMUNE_MUSCULOSKELETAL, ENDOCRINE_METABOLIC |
| Environment effect | Radiation dose-rate rises toward baseline + 1.05 mSv/h |
| Physiology effect | Stress and fatigue increase |
| Recovery condition | Event decay or manual termination |

Expected telemetry behavior:

- radiation dose rate rises;
- daily radiation accumulates;
- cumulative mission radiation accumulates;
- post-event tracking continues.

---

## Additional scenarios

### MISSED_ARED

- Severity: MODERATE
- Duration: 7 days
- Effect: ARED adherence is suppressed; musculoskeletal deconditioning accelerates.

### ENVIRONMENTAL_EQUIPMENT_MALFUNCTION

- Severity: HIGH
- Duration: 1 hour
- Effect: ppCO2 rises and environmental stress increases.

---

## Scenario composition

Scenarios can be active simultaneously. Effects are additive and bounded by validation limits.

Scenario IDs:

- `HYPERCAPNIC_CABIN`
- `NEUROCOGNITIVE_FATIGUE`
- `SANS_FLUID_SHIFT`
- `SOLAR_PARTICLE_EVENT`
- `MISSED_ARED`
- `ENVIRONMENTAL_EQUIPMENT_MALFUNCTION`
