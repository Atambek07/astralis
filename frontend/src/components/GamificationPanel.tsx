// Геймификация: PVT-B и ARED-стрики, шкалы восстановления, HRV-биофидбек-пейсер.
// Реализация — Frontend-agent (SPEC 3).

import type { DailyTelemetryLog } from "../types/health";

export interface GamificationPanelProps {
  latestDaily: DailyTelemetryLog | null;
  aredStreakDays: number;
  pvtStreakDays: number;
}

export default function GamificationPanel(_props: GamificationPanelProps) {
  // TODO(SPEC 3): стрики, recovery bars и дыхательный пейсер по HRV.
  return null;
}
