// Браузерное зеркало backend/app/impact_predictor.py.
// Константы и формулы ДОЛЖНЫ совпадать с Python: см. AGENTS.md, раздел 3.2.
// Реализация — Frontend-agent (SPEC 3).

import type {
  DailyTelemetryLog,
  ImpactForecast,
  PhaseBaseline,
  QualityStatus,
  StreamTick,
  ThresholdSource,
  TimeToThresholdAlert,
} from "../types/health";

// --- Краткосрочная модель ---
export const ROLLING_WINDOW_SECONDS = 60;
export const VELOCITY_DECAY_TAU_SECONDS = 30.0;
export const SHORT_HORIZONS_MINUTES = [5, 15, 30] as const;
export const TTT_MAX_HORIZON_SECONDS = 6 * 3600;

// --- Кросс-системная связка при гиперкапнии ---
export const CO2_COUPLING_THRESHOLD_MMHG = 3.0;
export const CO2_TO_PVT_MS_PER_MMHG = 18.0;
export const CO2_TO_HRV_MS_PER_MMHG = -3.5;
export const CO2_TO_HR_BPM_PER_MMHG = 2.2;

// --- Пороги Time-to-Threshold ---
export const CO2_YELLOW_MMHG = 3.0;
export const CO2_RED_MMHG = 7.6;
export const HR_YELLOW_BPM = 100.0;
export const HR_RED_BPM = 130.0;
export const SPO2_YELLOW_PCT = 95.0;
export const SPO2_RED_PCT = 92.0;
export const PVT_YELLOW_DELTA_MS = 45.0;
export const PVT_RED_DELTA_MS = 120.0;
export const HRV_YELLOW_DELTA_MS = -6.0;
export const MFI_YELLOW = 35.0;
export const MFI_RED = 60.0;

// --- Долгосрочная модель ---
export const LONG_HORIZONS_DAYS = [7, 30, 90] as const;
export const VO2MAX_FLIGHT_MINIMUM = 36.5;
export const VO2MAX_DECAY_PER_MISSED_ARED_DAY = 0.18;
export const RADIATION_MISSION_BUDGET_MSV = 600.0;
export const GCR_DAILY_DOSE_MSV = 0.48;
export const SANS_LOGISTIC_INTERCEPT = -3.0;
export const SANS_LOGISTIC_FLUID_COEF = 0.9;
export const SANS_LOGISTIC_IOP_COEF = 0.10;
export const SANS_LOGISTIC_DAY_COEF = 0.006;

export const BOUNDS: Record<string, readonly [number, number]> = {
  cabin_ppco2: [0.0, 20.0],
  hr: [20.0, 250.0],
  hrv_rmssd: [0.0, 300.0],
  spo2: [50.0, 100.0],
  pvt_slowest10_rt: [100.0, 1000.0],
  mfi_risk_score: [0.0, 100.0],
  vo2max_ml_kg_min: [0.0, 100.0],
  cumulative_radiation_msv: [0.0, 5000.0],
};

export const OUTPUT_DECIMALS = 3;

// --- Версия модели, доверие и интервалы неопределённости ---
export const MODEL_VERSION = "astralis-impact-0.2.0";
export const LOW_CONFIDENCE_THRESHOLD = 0.60;
export const MIN_DATA_COMPLETENESS_PCT = 70.0;
export const MIN_VELOCITY_EPSILON = 1e-9;
export const PREDICTION_INTERVAL_Z = 1.96;
export const MAX_FORECAST_HORIZON_DAYS = 90;

export const THRESHOLD_SOURCE_BY_METRIC: Record<string, ThresholdSource> = {
  cabin_ppco2: "NASA_PUBLISHED",
  hr: "RESEARCH_REFERENCE",
  hrv_rmssd: "RESEARCH_REFERENCE",
  spo2: "NASA_PUBLISHED",
  pvt_slowest10_rt: "RESEARCH_REFERENCE",
  mfi_risk_score: "PROJECT_SIMULATION",
  vo2max_ml_kg_min: "NASA_PUBLISHED",
  cumulative_radiation_msv: "PROJECT_SIMULATION",
};

export const LOW_CONFIDENCE_REASONS = [
  "insufficient_history",
  "insufficient_baseline",
  "missing_metrics",
  "zero_or_negative_velocity",
  "already_crossed_threshold",
] as const;

export function computePredictionInterval(
  predictedValue: number,
  residualStd: number,
  confidenceZ = PREDICTION_INTERVAL_Z,
  bounds?: readonly [number, number],
): { lower: number; upper: number } {
  // TODO(SPEC 3): построить и клиппировать интервал прогноза.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function isLowConfidence(confidenceScore: number): boolean {
  // TODO(SPEC 3): сравнить с LOW_CONFIDENCE_THRESHOLD.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function assessForecastQuality(
  history: StreamTick[],
  baseline: PhaseBaseline,
  missingMetrics: string[],
): { confidenceScore: number; qualityStatus: QualityStatus; lowConfidence: boolean } {
  // TODO(SPEC 3): оценить полноту истории, базовой линии и пропуски.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function estimateVelocity(history: StreamTick[], metric: keyof StreamTick): number {
  // TODO(SPEC 3): взвешенный МНК-наклон за 60 секунд.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function projectMetric(
  currentValue: number,
  velocityPerSecond: number,
  horizonMinutes: number,
  bounds: readonly [number, number],
): number {
  // TODO(SPEC 3): линейная экстраполяция с клиппингом.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function applyCo2Coupling(
  ppco2Predicted: number,
  pvtPredicted: number,
  hrvPredicted: number,
  hrPredicted: number,
): { pvt: number; hrv: number; hr: number } {
  // TODO(SPEC 3): связка CO2 -> PVT/HRV/HR.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function computeTimeToThreshold(
  currentValue: number,
  velocityPerSecond: number,
  threshold: number,
  riskIncreasesWithMetric: boolean,
): number {
  // TODO(SPEC 3): TTT в секундах или -1.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function buildTimeToThresholdAlerts(
  tick: StreamTick,
  baseline: PhaseBaseline,
  velocities: Record<string, number>,
  currentMfi: number,
): TimeToThresholdAlert[] {
  // TODO(SPEC 3): собрать предупреждения для обратного отсчёта.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function buildShortTermHorizons(
  tick: StreamTick,
  baseline: PhaseBaseline,
  history: StreamTick[],
): ImpactForecast["short_term_horizons"] {
  // TODO(SPEC 3): прогнозы +5/+15/+30 минут.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function projectVo2max(currentVo2max: number, missedAredDays: number): number {
  // TODO(SPEC 3): дрейф VO2max.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function projectRadiation(
  cumulativeRadiationMsv: number,
  horizonDays: number,
  speDoseMsv = 0,
): { cumulativeMsv: number; remainingPct: number } {
  // TODO(SPEC 3): радиационная траектория.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function projectSansRisk(
  fluidShiftIndex: number,
  iopMmhg: number,
  horizonDays: number,
): number {
  // TODO(SPEC 3): логистическая вероятность SANS.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function buildLongTermTrajectory(
  latestDaily: DailyTelemetryLog,
  horizonDays: readonly number[] = LONG_HORIZONS_DAYS,
): ImpactForecast["long_term_trajectory"] {
  // TODO(SPEC 3): траектория +7/+30/+90 дней.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}
