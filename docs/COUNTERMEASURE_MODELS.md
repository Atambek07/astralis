# Countermeasure Models

**Owner:** Simulation Agent

Countermeasures affect the same physiological state used by the rest of the engine. They do not magically reset the astronaut to baseline.

---

## 1. ARED

ARED affects:

- musculoskeletal condition;
- VO2max, partially;
- exercise load;
- adherence and missed-session counters.

Model behavior:

- Completed ARED increases musculoskeletal condition.
- Missed ARED allows gradual microgravity-related decline.
- Effects are delayed and partial, not instant recovery.

---

## 2. Aerobic exercise

Aerobic exercise affects:

- VO2max;
- exercise load;
- cardiovascular adaptation.

Model behavior:

- Completed aerobic sessions increase VO2max.
- Missed sessions contribute to detraining.
- Individual adherence is configurable.

---

## 3. Sleep intervention

Sleep intervention affects:

- sleep debt;
- sleep efficiency;
- fatigue;
- cognitive performance.

Model behavior:

- It reduces the stress-related sleep penalty.
- It lowers existing sleep debt.
- It does not instantly remove all fatigue.

---

## 4. Environmental correction

Environmental correction affects:

- cabin ppCO2;
- stress;
- fatigue.

Model behavior:

- ppCO2 target returns to nominal.
- Stress and fatigue decrease gradually.
- Cognitive and cardiovascular effects recover with delay.

---

## 5. Countermeasure parameters

Each astronaut has individual parameters:

- ARED adherence
- aerobic adherence
- ARED session duration
- aerobic session duration
- musculoskeletal gain per ARED session
- VO2max gain per aerobic session
- general recovery rate
- sleep intervention effectiveness

---

## 6. Recovery dynamics

Recovery is represented as gradual relaxation, not instant normalization. Countermeasures interact with:

- fatigue;
- stress;
- sleep debt;
- musculoskeletal condition;
- VO2max;
- fluid shift and SANS-related indicators through the shared physiological state.
