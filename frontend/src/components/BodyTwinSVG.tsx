// Интерактивная 2D SVG-модель астронавта: 6 систем, статусы светофора.
// Реализация — Frontend-agent (SPEC 3).

import type { TriageAssessment } from "../types/health";

export interface BodyTwinSVGProps {
  assessment: TriageAssessment | null;
  onSystemSelect?: (systemId: string) => void;
}

export default function BodyTwinSVG(_props: BodyTwinSVGProps) {
  // TODO(SPEC 3): отрисовать SVG-тело и раскрасить системы по triage_status.
  return null;
}
