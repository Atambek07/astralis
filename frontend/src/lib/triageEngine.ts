// Браузерное зеркало backend/app/triage_engine.py.
// Константы и формулы ДОЛЖНЫ совпадать с Python до последнего знака:
// см. AGENTS.md, раздел 3.1 "Multi-Signal Fusion Index".
// Реализация — Frontend-agent (SPEC 3).

import type {
  PhaseBaseline,
  QualityStatus,
  StreamTick,
  ThresholdSource,
  TriageStatus,
} from "../types/health";

// --- Веса и шкала MFI ---
export const MFI_WEIGHTS = {
  hr: 0.15,
  hrv_rmssd: 0.20,
  pvt_slowest10_rt: 0.25,
  sleep: 0.15,
  co2: 0.25,
} as const;

export const MFI_SCALE = 100.0 / 3.0;

// --- Диапазон субшкал и делители ---
export const MAX_SUBSCORE = 3.0;
export const HR_DIVISOR = 4.0;
export const HRV_DIVISOR = 6.0;
export const PVT_DIVISOR = 45.0;
export const SLEEP_DIVISOR = 2.0;
export const CO2_DIVISOR = 1.5;

// --- Опорные значения ---
export const SLEEP_EFFICIENCY_BASELINE = 91.8;
export const CO2_BASELINE_MMHG = 2.5;
export const CO2_FUSION_THRESHOLD = 3.0;
export const IOP_SANS_THRESHOLD = 21.0;

// --- Бонусы мультисигнальной фузии ---
export const FUSION_NEURO_DELTA = 15.0;
export const FUSION_SANS_DELTA = 10.0;

// --- Границы светофора ---
export const MFI_YELLOW_THRESHOLD = 35.0;
export const MFI_RED_THRESHOLD = 60.0;

// --- Жёсткие RED-оверрайды ---
export const RED_PPCO2_MMHG = 7.6;
export const RED_SPO2_PCT = 92.0;
export const RED_HR_BPM = 130.0;
export const RED_DOSE_RATE_MSV_H = 1.0;

// --- Округление для паритета ---
export const OUTPUT_DECIMALS = 3;

// --- Версия модели и пороги безопасности данных ---
export const MODEL_VERSION = "astralis-triage-0.2.0";
export const MIN_DATA_COMPLETENESS_PCT = 70.0;
export const MIN_BASELINE_SAMPLE_DAYS = 7;
export const MIN_CONFIDENCE_FOR_GREEN = 0.70;
export const MFI_THRESHOLD_SOURCE: ThresholdSource = "PROJECT_SIMULATION";

// Метрики, без которых MFI нельзя считать полноценным.
export const REQUIRED_TRIAGE_METRICS = [
  "hr",
  "hrv_rmssd",
  "spo2",
  "cabin_ppco2",
  "pvt_slowest10_rt",
  "iop_mmhg",
] as const;

export type SubscoreKey = "hr" | "hrv_rmssd" | "pvt_slowest10_rt" | "sleep" | "co2";

export interface MfiResult {
  mfi_risk_score: number;
  triage_status: TriageStatus;
  subscores: Record<SubscoreKey, number>;
  fusion_delta: number;
  override_reason: string | null;
  active_fusion_patterns: string[];
  requires_eva_hold: boolean;
  data_completeness_pct: number;
  missing_metrics: string[];
  confidence_score: number;
  data_quality_status: QualityStatus;
  requires_human_review: boolean;
  model_version: string;
  threshold_source: ThresholdSource;
}

export function assessDataCompleteness(
  tick: StreamTick,
  baseline: PhaseBaseline,
): { completenessPct: number; missingMetrics: string[] } {
  // TODO(SPEC 3): проверить реальные поля, полноту и валидность базовой линии.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function isBaselineSufficient(baseline: PhaseBaseline): boolean {
  // TODO(SPEC 3): sample_days, sample_size и data_completeness_pct.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function mapStatusWithQuality(
  mfiScore: number,
  dataCompletenessPct: number,
  baselineSufficient: boolean,
  confidenceScore: number,
): TriageStatus {
  // TODO(SPEC 3): INSUFFICIENT_DATA при неполных данных, иначе обычный светофор.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function requiresHumanReview(
  status: TriageStatus,
  confidenceScore: number,
  overrideReason: string | null,
): boolean {
  // TODO(SPEC 3): RED, INSUFFICIENT_DATA и низкое доверие требуют человека.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function computeSubscores(
  tick: StreamTick,
  baseline: PhaseBaseline,
  sleepEfficiencyPct: number,
): Record<SubscoreKey, number> {
  // TODO(SPEC 3): реализовать s_HR, s_HRV, s_PVT, s_Sleep, s_CO2.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function computeFusionDelta(
  tick: StreamTick,
  subscores: Record<SubscoreKey, number>,
  visualSymptoms: boolean,
): { delta: number; patterns: string[] } {
  // TODO(SPEC 3): реализовать Delta_fusion и паттерны фузии.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function evaluateRedOverrides(
  tick: StreamTick,
  visualSymptoms: boolean,
  orthostaticPresyncope: boolean,
  sansEdema: boolean,
): string | null {
  // TODO(SPEC 3): реализовать жёсткие RED-оверрайды.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function mapStatus(mfiScore: number): TriageStatus {
  // TODO(SPEC 3): GREEN < 35 <= YELLOW < 60 <= RED.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function computeMfi(
  tick: StreamTick,
  baseline: PhaseBaseline,
  sleepEfficiencyPct: number,
  visualSymptoms = false,
  orthostaticPresyncope = false,
  sansEdema = false,
): MfiResult {
  // TODO(SPEC 3): собрать MFI: субшкалы -> BaseRisk -> Delta_fusion -> RED.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function affectedSystemsFor(
  subscores: Record<SubscoreKey, number>,
  tick: StreamTick,
): string[] {
  // TODO(SPEC 3): сопоставить субшкалы с шестью системами тела.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}

export function recommendedProtocolsFor(
  status: TriageStatus,
  activePatterns: string[],
): string[] {
  // TODO(SPEC 3): подобрать протоколы из triage_protocols.json.
  throw new Error("Not implemented — Frontend-agent (SPEC 3).");
}
