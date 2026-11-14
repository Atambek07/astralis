// Канонические контракты данных ASTRALIS + IMPACT (TypeScript-зеркало schemas.py).
// ЭТОТ ФАЙЛ ДОЛЖЕН БЫТЬ ПОЛНОСТЬЮ ИДЕНТИЧЕН backend/app/schemas.py и shared/contracts.schema.json.
// Любое изменение здесь требует синхронного изменения Python-моделей и JSON Schema.
// Комментарии — на русском, имена полей и строковые значения — строго на английском.

export type MissionPhase =
  | "PHASE_1_ACUTE_ADAPTATION"
  | "PHASE_2_LONG_DURATION";

// INSUFFICIENT_DATA — явный отказ классифицировать неполные данные как GREEN.
export type TriageStatus = "GREEN" | "YELLOW" | "RED" | "INSUFFICIENT_DATA";

export type BodySystemId =
  | "CARDIOVASCULAR"
  | "NEURO_OCULAR_SANS"
  | "NEURO_BEHAVIORAL"
  | "RESPIRATORY_ENV"
  | "ENDOCRINE_METABOLIC"
  | "IMMUNE_MUSCULOSKELETAL";

export type CommDelayProfile = "LEO" | "LUNAR" | "MARS";

export type BiologicalSex = "FEMALE" | "MALE" | "OTHER";

export type DetectorId =
  | "DET-01"
  | "DET-02"
  | "DET-03"
  | "DET-04"
  | "DET-05"
  | "DET-06"
  | "DET-07";

export type DetectorSeverity = "LOW" | "MODERATE" | "HIGH" | "CRITICAL";

export type ForecastMetric =
  | "cabin_ppco2"
  | "hr"
  | "hrv_rmssd"
  | "spo2"
  | "pvt_slowest10_rt"
  | "mfi_risk_score"
  | "vo2max_ml_kg_min"
  | "cumulative_radiation_msv";

// Классификация происхождения каждого измерения и производного признака.
export type SourceType = "NASA_REAL" | "NASA_DERIVED" | "SYNTHETIC";

export type QualityStatus =
  | "VALIDATED"
  | "ACCEPTED"
  | "VALID"
  | "VALID_WITH_WARNINGS"
  | "SUSPECT"
  | "MISSING"
  | "INVALID"
  | "INVALID_UNIT"
  | "INSUFFICIENT_BASELINE"
  | "UNVERIFIED"
  | "NOT_ASSESSED";

// Происхождение клинического или модельного порога.
export type ThresholdSource =
  | "NASA_PUBLISHED"
  | "RESEARCH_REFERENCE"
  | "EXPERIMENTAL"
  | "PROJECT_SIMULATION";

export type VerificationStatus =
  | "VERIFIED_METADATA"
  | "VERIFIED_FILES"
  | "UNVERIFIED"
  | "UNAVAILABLE"
  | "CACHE_FALLBACK";

export type FallbackStatus =
  | "NONE"
  | "CACHE_FALLBACK"
  | "SYNTHETIC_FALLBACK"
  | "UNAVAILABLE";

export type DataModality =
  | "CONTINUOUS_TELEMETRY"
  | "DAILY_AGGREGATE"
  | "LAB_PANEL"
  | "OMICS"
  | "MICROBIOME"
  | "ENVIRONMENTAL"
  | "RADIATION"
  | "QUESTIONNAIRE"
  | "IMAGING"
  | "OTHER";

export type DatasetCategory =
  | "DIRECT_HUMAN_SPACEFLIGHT"
  | "HUMAN_SPACEFLIGHT_ANALOG"
  | "SUPPORTING_BIOLOGICAL_EVIDENCE"
  | "ENVIRONMENTAL_TELEMETRY"
  | "RADIATION_EVIDENCE"
  | "OTHER_RELEVANT_RESEARCH";

export type IngestionStatus =
  | "DISCOVERED"
  | "CATALOGUED"
  | "DOWNLOADED"
  | "PROCESSED"
  | "REJECTED"
  | "UNAVAILABLE";

export type EvidenceLevel =
  | "NASA_OFFICIAL_REQUIREMENT"
  | "NASA_TECHNICAL_GUIDANCE"
  | "PEER_REVIEWED_FINDING"
  | "RESEARCH_REFERENCE"
  | "PROJECT_SIMULATION_ASSUMPTION";

// Одна запись происхождения для измерения или производного признака.
// Отсутствующие в источнике значения равны null и никогда не выдумываются.
export interface ProvenanceRecord {
  provenance_id: string;
  source_type: SourceType;
  nasa_study_id: string | null;
  nasa_dataset_id: string | null;
  source_file: string | null;
  source_url: string | null;
  publication_reference: string | null;
  subject_id: string | null;
  collection_timepoint: string | null;
  measurement_timestamp: string | null;
  measurement_unit: string | null;
  original_value: string | null;
  normalized_value: number | null;
  processing_method: string;
  quality_status: QualityStatus;
  metric_key: string | null;
  fallback_status: FallbackStatus;
  derived_from: string[];
  source_verified_utc: string | null;
  notes: string | null;
  source_publication?: string | null;
  sample_id?: string | null;
  measurement_name?: string | null;
  original_unit?: string | null;
  normalized_unit?: string | null;
  processing_version?: string | null;
  generated_at_utc?: string | null;
  source_file_sha256?: string | null;
  license_or_access_terms?: string | null;
  download_timestamp?: string | null;
  processing_timestamp?: string | null;
  pipeline_version?: string | null;
  generator_name?: string | null;
  generator_version?: string | null;
  random_seed?: number | null;
  scenario_id?: string | null;
  scenario_configuration?: Record<string, unknown> | null;
  generation_timestamp?: string | null;
}

export interface ProvenanceManifest {
  manifest_id: string;
  bundle_id: string;
  manifest_version: string;
  generated_at_utc: string;
  fallback_status: FallbackStatus;
  records: ProvenanceRecord[];
}

// Один 1-герцовый тик телеметрии.
export interface StreamTick {
  timestamp: string; // ISO-8601 UTC, например 2026-05-01T08:00:00Z
  mission_day: number; // 1-based день миссии
  mission_phase: MissionPhase;
  astronaut_id: string;
  source_type: SourceType; // прямая метка источника измерения

  hr: number; // bpm
  hrv_rmssd: number; // ms
  spo2: number; // %
  systolic_bp: number; // mmHg
  diastolic_bp: number; // mmHg
  temp_c: number; // Celsius
  resp_rate: number; // breaths/min
  iop_mmhg: number; // mmHg

  cabin_ppco2: number; // mmHg
  radiation_dose_rate: number; // mSv/h

  pvt_slowest10_rt: number; // ms

  provenance_ids: string[]; // ссылки на ProvenanceRecord
}

// Суточный агрегированный лог для 180-дневной серии.
export interface DailyTelemetryLog extends StreamTick {
  sleep_duration_h: number;
  sleep_efficiency_pct: number;
  sleep_shift_active: boolean;

  mood_stress_vas: number; // 0-100
  pvt_mean_rt_ms: number;
  pvt_lapses_count: number;

  fluid_shift_index: number; // 0-3
  sans_visual_symptoms: boolean;

  daily_radiation_msv: number;
  cumulative_radiation_msv: number;

  ared_exercise_completed: boolean;
  vo2max_ml_kg_min: number;
  respiratory_exchange_ratio: number; // RQ, вход DET-07
}

// Проверяемая запись исследования NASA OSDR.
export interface NasaStudyRecord {
  study_id: string;
  title: string | null;
  description: string | null;
  mission: string | null;
  verification_status: VerificationStatus;
  metadata_url: string | null;
  file_index_url: string | null;
  s3_prefix: string | null;
  dataset_ids: string[];
  continuous_telemetry_available: boolean | null;
  last_verified_utc: string | null;
  notes: string | null;
  study_category?: DatasetCategory | null;
  organism?: string | null;
  subject_count?: number | null;
  sample_count?: number | null;
  assay_types?: string[];
  available_measurements?: string[];
  collection_timepoints?: string[];
  file_count?: number | null;
  downloaded_file_count?: number | null;
  public_access_status?: string | null;
  relevance_score?: number | null;
  scientific_relevance?: string | null;
  limitations?: string[];
  source_url?: string | null;
  publication_references?: string[];
  ingestion_status?: IngestionStatus | null;
  rejection_reason?: string | null;
}

// Проверяемая запись набора данных внутри исследования OSDR.
export interface NasaDatasetRecord {
  dataset_id: string;
  study_id: string;
  title: string | null;
  modality: DataModality;
  measurement_types: string[];
  measurement_units: string[];
  subject_count: number | null;
  timepoint_count: number | null;
  file_count: number | null;
  access_level: string | null;
  verification_status: VerificationStatus;
  source_url: string | null;
  last_verified_utc: string | null;
  continuous_telemetry: boolean | null;
  notes: string | null;
  category?: DatasetCategory | null;
  assay_types?: string[];
  collection_timepoints?: string[];
  public_files?: number | null;
  restricted_files?: number | null;
  downloaded_files?: number | null;
  relevance_score?: number | null;
  scientific_relevance?: string | null;
  limitations?: string[];
  publication_references?: string[];
  ingestion_status?: IngestionStatus | null;
  source_file_names?: string[];
}

// Фазовая базовая линия: Phase 1 (дни 1-14) и Phase 2 (дни 15-180+).
export interface PhaseBaseline {
  baseline_id: string;
  astronaut_id: string;
  mission_phase: MissionPhase;
  window_start_day: number;
  window_end_day: number;
  sample_days: number;

  mean_hr: number;
  sd_hr: number;
  mean_hrv_rmssd: number;
  sd_hrv_rmssd: number;
  mean_pvt_slowest10_rt: number;
  sd_pvt_slowest10_rt: number;
  mean_sleep_efficiency_pct: number;
  mean_cabin_ppco2: number;
  generated_at_utc: string;

  baseline_source_ids: string[];
  baseline_population: string;
  baseline_sample_size: number;
  data_completeness_pct: number;
  missing_metrics: string[];
  confidence_score: number;
  model_version: string;
  threshold_source: ThresholdSource;
  provenance_ids: string[];
  metric_statistics?: Array<Record<string, unknown>>;
  evidence_references?: string[];
  limitations?: string[];
}

export interface TriageAssessment {
  timestamp: string;
  astronaut_id: string;
  mission_phase: MissionPhase;
  mfi_risk_score: number; // 0-100
  triage_status: TriageStatus;
  active_fusion_patterns: string[];
  affected_systems: BodySystemId[];
  recommended_protocol_ids: string[];
  requires_eva_hold: boolean;

  data_completeness_pct: number;
  missing_metrics: string[];
  confidence_score: number;
  model_version: string;
  data_quality_status: QualityStatus;
  requires_human_review: boolean;
  provenance_ids: string[];
}

export interface DetectorResult {
  detector_id: DetectorId;
  name: string;
  triggered: boolean;
  severity: DetectorSeverity;
  confidence: number; // 0-1, это и есть confidence score детектора
  clinical_summary: string;
  nasa_references: string[];
  recommended_action: string;

  threshold_source: ThresholdSource;
  data_completeness_pct: number;
  model_version: string;
  provenance_ids: string[];
}

export interface ShortTermHorizonPrediction {
  horizon_minutes: 5 | 15 | 30;
  cabin_ppco2: number;
  hr: number;
  hrv_rmssd: number;
  spo2: number;
  pvt_slowest10_rt: number;
  mfi_risk_score: number;

  prediction_lower_bound: Record<string, number>;
  prediction_upper_bound: Record<string, number>;
  confidence_score: number;
  provenance_ids: string[];
}

export interface TimeToThresholdAlert {
  metric: ForecastMetric;
  current_value: number;
  target_threshold: number;
  target_status: TriageStatus; // только GREEN, YELLOW или RED
  seconds_remaining: number; // 0 = порог уже пересечён, -1 = не прогнозируется
  explanation: string;

  threshold_source: ThresholdSource;
  threshold_already_crossed: boolean;
  velocity_per_second: number;
  confidence_score: number;
  prediction_lower_bound: number;
  prediction_upper_bound: number;
  provenance_ids: string[];
}

export interface LongTermTrajectoryPoint {
  horizon_days: 7 | 30 | 90;
  vo2max_ml_kg_min: number;
  cumulative_radiation_msv: number;
  radiation_budget_remaining_pct: number; // 0-100
  sans_risk_probability: number; // 0-1

  prediction_lower_bound: Record<string, number>;
  prediction_upper_bound: Record<string, number>;
  confidence_score: number;
  provenance_ids: string[];
}

export interface ImpactForecast {
  astronaut_id: string;
  generated_at_utc: string;
  short_term_horizons: ShortTermHorizonPrediction[];
  time_to_threshold_alerts: TimeToThresholdAlert[];
  long_term_trajectory: LongTermTrajectoryPoint[];

  model_version: string;
  confidence_score: number;
  is_low_confidence: boolean;
  data_completeness_pct: number;
  missing_metrics: string[];
  provenance_ids: string[];
}

export interface SbarMedicalReport {
  report_id: string;
  generated_at_utc: string;
  comm_delay_profile: CommDelayProfile;
  round_trip_latency_sec: number;
  situation: string;
  background: string;
  assessment: string;
  recommendation: string;
  attached_telemetry_snapshot: StreamTick;
  nasa_protocol_citations: string[];
  model_version: string;
  provenance_ids: string[];
}

// --- Вспомогательные сущности офлайн-бандла ---

export interface AstronautProfile {
  astronaut_id: string;
  display_name: string;
  mission_role: string;
  age: number;
  sex: BiologicalSex;
  height_cm: number;
  mass_kg: number;
  mission_name: string;
  mission_duration_days: number;
  is_control: boolean;
  source_type: SourceType; // синтетический экипаж не выдаётся за реальный
  provenance_ids: string[];
}

export interface AnomalyManifestEntry {
  anomaly_id: string;
  astronaut_id: string;
  detector_id: DetectorId;
  label: string;
  onset_utc: string;
  yellow_utc: string | null;
  red_utc: string | null;
  peak_utc: string | null;
  recovery_utc: string | null;
  affected_systems: BodySystemId[];
  description: string;
  source_type: SourceType;
  provenance_ids: string[];
  scenario_id?: string | null;
  anomaly_type?: string | null;
  start_timestamp?: string | null;
  yellow_timestamp?: string | null;
  red_timestamp?: string | null;
  peak_timestamp?: string | null;
  recovery_timestamp?: string | null;
  affected_metrics?: string[];
  expected_triage_status?: TriageStatus | null;
  expected_trigger_conditions?: string[];
  scenario_configuration?: Record<string, unknown> | null;
  scientific_rationale?: string | null;
  evidence_references?: string[];
}

export interface NasaEvidenceCard {
  card_id: string;
  title: string;
  body_system: BodySystemId;
  phenomenon: string;
  why_it_happens: string;
  countermeasure: string;
  nasa_report_id: string;
  source_url: string;
  tags: string[];
  provenance_ids: string[];
  detector_id?: string | null;
  clinical_question?: string | null;
  scientific_mechanism?: string | null;
  observed_findings?: string | null;
  relevance_to_astronaut_health?: string | null;
  applicable_metrics?: string[];
  threshold_evidence?: string | null;
  nasa_document_ids?: string[];
  study_ids?: string[];
  publication_title?: string | null;
  publication_doi?: string | null;
  publication_url?: string | null;
  official_nasa_url?: string | null;
  evidence_level?: EvidenceLevel | null;
  limitations?: string[];
  data_type?: string | null;
  last_verified_at?: string | null;
}

export interface TriageProtocol {
  protocol_id: string;
  title: string;
  severity: DetectorSeverity;
  trigger_condition: string;
  steps: string[];
  escalate_if: string[];
  citation: string;
  provenance_ids: string[];
  applicable_detector_ids?: string[];
  applicable_body_systems?: string[];
  trigger_conditions?: string[];
  triage_status?: TriageStatus | null;
  immediate_actions?: string[];
  monitoring_instructions?: string[];
  escalation_conditions?: string[];
  communication_requirements?: string[];
  contraindications_if_known?: string[];
  source_references?: string[];
  evidence_level?: EvidenceLevel | null;
  limitations?: string[];
}

export interface MedicalGuideline {
  guideline_id: string;
  title: string;
  category: string;
  summary: string;
  key_values: Record<string, number>;
  threshold_source: ThresholdSource;
  citation: string;
  source_url: string;
  provenance_ids: string[];
  organization?: string | null;
  document_id?: string | null;
  document_version?: string | null;
  publication_date?: string | null;
  applicable_body_systems?: string[];
  relevant_metric?: string | null;
  threshold_if_explicitly_published?: Record<string, number> | null;
  recommendation?: string | null;
  scientific_rationale?: string | null;
  evidence_level?: EvidenceLevel | null;
  applicability?: string | null;
  limitations?: string[];
}

export interface LaboratoryResult {
  result_id: string;
  test_name: string;
  value: number | null;
  original_value: string | null;
  unit: string | null;
  normalized_unit: string | null;
  sample_type?: string | null;
  collection_timepoint?: string | null;
  subject_id?: string | null;
  source_study_id?: string | null;
  source_file?: string | null;
  reference_interval_low?: number | null;
  reference_interval_high?: number | null;
  assay_method?: string | null;
  quality_status: QualityStatus;
  provenance_id: string;
}

export interface LaboratoryPanel {
  panel_id: string;
  astronaut_id: string;
  collected_at_utc: string;
  mission_day: number;
  panel_type: string; // CBC | CMP | CYTOKINES
  source_type: SourceType;
  results: Record<string, number>;
  interpretation: string;
  data_completeness_pct: number;
  provenance_ids: string[];
  subject_id?: string | null;
  source_study_ids?: string[];
  sample_type?: string | null;
  quality_status?: QualityStatus | null;
  results_detail?: LaboratoryResult[];
}
