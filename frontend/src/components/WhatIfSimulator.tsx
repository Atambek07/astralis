// What-If симулятор: SPE, отказ CDRA по CO2, слэм-сдвиг, пропуск ARED.
// Реализация — Frontend-agent (SPEC 3).

import type { InjectedFault } from "../store/useMissionStore";

export interface WhatIfSimulatorProps {
  activeFaults: InjectedFault[];
  onInject: (fault: InjectedFault) => void;
  onReset: () => void;
}

export default function WhatIfSimulator(_props: WhatIfSimulatorProps) {
  // TODO(SPEC 3): кнопки инъекции отказов и визуализация активных сценариев.
  return null;
}
