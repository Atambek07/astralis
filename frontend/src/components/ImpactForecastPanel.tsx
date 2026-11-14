// IMPACT: траектория прогноза, обратный отсчёт Time-to-Threshold и риски миссии.
// Реализация — Frontend-agent (SPEC 3).

import type { ImpactForecast } from "../types/health";

export interface ImpactForecastPanelProps {
  forecast: ImpactForecast | null;
}

export default function ImpactForecastPanel(_props: ImpactForecastPanelProps) {
  // TODO(SPEC 3): график +5/+15/+30 мин, TTT-таймеры и +7/+30/+90 дней.
  return null;
}
