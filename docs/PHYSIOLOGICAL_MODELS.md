# Physiological Models

**Owner:** Simulation Agent  
**Status:** Implemented engineering model.  
**Important:** This is a research and demonstration simulation, not a clinically validated digital twin.

---

## 1. Evidence classification

Each coefficient is labeled with one of the following evidence levels:

| Level | Meaning |
| --- | --- |
| `NASA_MEASURED` | Directly measured NASA data. |
| `PUBLISHED_SCIENTIFIC` | Published peer-reviewed or NASA scientific evidence. |
| `DERIVED_PARAMETER` | Parameter derived from a published relationship. |
| `MODEL_ASSUMPTION` | Engineering assumption used by this model. |
| `SYNTHETIC_DEMONSTRATION` | Demonstration parameter for synthetic simulation only. |

The engine does not claim NASA calibration.

---

## 2. Cardiovascular model

State variables:

- `hr`
- `hrv_rmssd`
- `systolic_bp`
- `diastolic_bp`

Target relaxation:

```text
target_hr =
    baseline_hr
    + stress * stress_hr_gain
    + co2_excess * co2_hr_gain
    + exercise_load * exercise_hr_gain
    + fatigue * 2.0
    + fluid_shift_index * 0.5

hr(t + dt) = hr(t) + (target_hr - hr(t)) * (1 - exp(-dt / tau_hr))
```

Similar relaxation is used for HRV, systolic pressure, diastolic pressure, SpO2, respiratory rate, temperature, and PVT metrics.

CO2 and stress influence HR and HRV in opposite directions, representing the documented direction of autonomic response.

---

## 3. Respiratory model

State variables:

- `spo2`
- `resp_rate`
- `temp_c`

Main coupling:

```text
target_resp_rate = baseline_resp_rate
    + co2_excess * co2_resp_gain
    + exercise_load * 3.0

target_spo2 = baseline_spo2
    - co2_excess * co2_spo2_loss
    - fatigue * 0.2
```

---

## 4. Cognitive and fatigue model

State variables:

- `fatigue`
- `stress`
- `pvt_mean_rt_ms`
- `pvt_slowest10_rt_ms`
- `pvt_lapses_count`
- `sleep_debt_h`
- `circadian_misalignment`

Fatigue accumulates from sleep debt, stress, and environmental stress.

PVT slowing increases with fatigue, stress, elevated CO2, and sleep debt.

PVT lapses are probabilistic, bounded, and derived from fatigue and sleep debt. They are not treated as diagnosis.

---

## 5. Sleep and circadian model

Daily update:

```text
sleep_duration = sleep_need
    - stress * stress_sleep_penalty
    - environmental_stress * environment_sleep_penalty
    + Gaussian variation

sleep_debt(t+1) = max(0, sleep_debt(t) + sleep_need - sleep_duration)
```

Sleep intervention reduces the penalty and lowers existing sleep debt, but does not instantly reset it.

---

## 6. Fluid shift and SANS-related risk

State variables:

- `fluid_shift_index`
- `iop_mmhg`
- `sans_risk`

Fluid shift relaxes toward a microgravity-driven target:

```text
fluid_shift_target = fluid_shift_max * microgravity_exposure
```

IOP relaxes toward:

```text
baseline_iop + fluid_shift_index * iop_fluid_shift_gain
```

SANS-related risk is a bounded logistic-style indicator:

```text
z = fluid_shift * sans_risk_gain_fluid_shift
  + max(0, IOP - 20) * sans_risk_gain_iop
  - 1.0

sans_risk = 1 / (1 + exp(-z))
```

This is a risk indicator, not an intracranial-pressure measurement or clinical diagnosis.

---

## 7. Musculoskeletal and VO2max adaptation

State variables:

- `musculoskeletal_condition`
- `vo2max`

ARED improves musculoskeletal condition gradually. Missed ARED and microgravity exposure cause gradual decline.

Aerobic exercise improves VO2max. Missed ARED contributes to detraining.

VO2max decline uses a per-day detraining coefficient and is not an instant drop.

---

## 8. Radiation model

Environment variables:

- `radiation_dose_rate_msv_h`
- `daily_radiation_msv`
- `cumulative_radiation_msv`

Cumulative dose update:

```text
delta_msv = dose_rate_msv_h * dt_seconds / 3600
daily_radiation += delta_msv
cumulative_radiation += delta_msv
```

Radiation is monotonic nondecreasing in cumulative dose.

The model does not invent NASA career limits or safety thresholds.

---

## 9. Stochastic variation

The engine uses bounded Ornstein-Uhlenbeck noise for:

- HR
- HRV
- SpO2
- temperature
- respiratory rate
- PVT

Each astronaut has separate noise parameters and variability scaling. Noise is not a substitute for physiology.

---

## 10. Validation limits

Validation bounds include:

- HR: 20-250 bpm
- HRV RMSSD: 0-300 ms
- SpO2: 50-100 %
- Systolic pressure: 50-260 mmHg
- Diastolic pressure: 20-160 mmHg
- Temperature: 30-45 C
- ppCO2: 0-20 mmHg
- radiation dose rate: 0-1000 mSv/h
- fluid shift index: 0-3
- VO2max: 0-100 mL/kg/min

Clamping is a safety boundary, not a substitute for stable dynamics.
