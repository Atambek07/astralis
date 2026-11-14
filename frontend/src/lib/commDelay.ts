// Очередь задержки глубокого космоса.
// LEO — 0 с, Луна — 30 с в одну сторону, Марс — 1320 с (22 минуты) в одну сторону.
// Реализация очереди — Frontend-agent (SPEC 3).

import type { CommDelayProfile } from "../types/health";

export interface CommDelaySpec {
  label: string;
  oneWayLatencySec: number;
  roundTripLatencySec: number;
}

export const COMM_DELAY_PROFILES: Record<CommDelayProfile, CommDelaySpec> = {
  LEO: {
    label: "Low Earth Orbit (real-time)",
    oneWayLatencySec: 0,
    roundTripLatencySec: 0,
  },
  LUNAR: {
    label: "Lunar vicinity (30 s one-way)",
    oneWayLatencySec: 30,
    roundTripLatencySec: 60,
  },
  MARS: {
    label: "Mars deep space (22 min one-way)",
    oneWayLatencySec: 1320,
    roundTripLatencySec: 2640,
  },
};

export interface DelayedPacket<T> {
  id: string;
  payload: T;
  enqueuedAtMs: number;
  deliverAtMs: number;
}

export class CommDelayQueue<T> {
  private readonly profile: CommDelayProfile;
  private readonly packets: DelayedPacket<T>[] = [];

  constructor(profile: CommDelayProfile) {
    this.profile = profile;
  }

  // TODO(SPEC 3): реализовать постановку пакета в очередь с учётом задержки.
  enqueue(payload: T, nowMs: number = Date.now()): DelayedPacket<T> {
    throw new Error("Not implemented — Frontend-agent (SPEC 3).");
  }

  // TODO(SPEC 3): вернуть пакеты, дошедшие до Земли к моменту nowMs.
  drainReady(nowMs: number = Date.now()): DelayedPacket<T>[] {
    throw new Error("Not implemented — Frontend-agent (SPEC 3).");
  }

  get spec(): CommDelaySpec {
    return COMM_DELAY_PROFILES[this.profile];
  }

  // Количество пакетов, ещё не доставленных на Землю.
  get pendingCount(): number {
    return this.packets.length;
  }
}
