// Клинический компендиум NASA, лабораторные панели и конструктор SBAR-отчёта.
// Реализация — Frontend-agent (SPEC 3).

import type { LaboratoryPanel, MedicalGuideline } from "../types/health";

export interface MedicalGuidelinesDrawerProps {
  open: boolean;
  guidelines: MedicalGuideline[];
  labPanels: LaboratoryPanel[];
  onClose: () => void;
}

export default function MedicalGuidelinesDrawer(_props: MedicalGuidelinesDrawerProps) {
  // TODO(SPEC 3): выдвижная панель с поиском, лабораторией и SBAR-builder.
  return null;
}
