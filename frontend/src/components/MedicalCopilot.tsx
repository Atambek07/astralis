// Детерминированный медицинский ассистент на простом английском + NASA Evidence Cards.
// Реализация — Frontend-agent (SPEC 3).

import type { DetectorResult, TriageAssessment } from "../types/health";

export interface MedicalCopilotProps {
  assessment: TriageAssessment | null;
  detectors: DetectorResult[];
}

export default function MedicalCopilot(_props: MedicalCopilotProps) {
  // TODO(SPEC 3): собрать объяснения без LLM, только по правилам и evidence cards.
  return null;
}
