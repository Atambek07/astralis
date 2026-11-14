// Zustand-хранилище миссии: экипаж, активный тик/день, профиль задержки, симулятор.
// Реализация UI-логики — Frontend-agent (SPEC 3).

import { create } from "zustand";

import type {
  AstronautProfile,
  CommDelayProfile,
  StreamTick,
} from "../types/health";

export type PlaybackSpeed = 1 | 10 | 60;

export type InjectedFault =
  | "SPE"
  | "CDRA_CO2_FAULT"
  | "SLAM_SHIFT"
  | "MISSED_ARED";

export interface MissionStoreState {
  crew: AstronautProfile[];
  activeAstronautId: string | null;
  activeTick: StreamTick | null;
  activeDay: number;
  delayProfile: CommDelayProfile;
  playbackSpeed: PlaybackSpeed;
  isPlaying: boolean;
  liveTicks: StreamTick[];
  injectedFaults: InjectedFault[];

  setCrew: (crew: AstronautProfile[]) => void;
  setActiveAstronaut: (astronautId: string) => void;
  pushTick: (tick: StreamTick) => void;
  setActiveDay: (day: number) => void;
  setDelayProfile: (profile: CommDelayProfile) => void;
  setPlaybackSpeed: (speed: PlaybackSpeed) => void;
  setPlaying: (playing: boolean) => void;
  injectFault: (fault: InjectedFault) => void;
  reset: () => void;
}

const initialState = {
  crew: [] as AstronautProfile[],
  activeAstronautId: null as string | null,
  activeTick: null as StreamTick | null,
  activeDay: 1,
  delayProfile: "LEO" as CommDelayProfile,
  playbackSpeed: 1 as PlaybackSpeed,
  isPlaying: false,
  liveTicks: [] as StreamTick[],
  injectedFaults: [] as InjectedFault[],
};

// Хранилище намеренно минимальное: бизнес-логика живёт в lib/*.
export const useMissionStore = create<MissionStoreState>((set) => ({
  ...initialState,

  setCrew: (crew) => set({ crew }),

  setActiveAstronaut: (astronautId) =>
    set({ activeAstronautId: astronautId, liveTicks: [], activeTick: null }),

  pushTick: (tick) =>
    set((state) => ({
      activeTick: tick,
      activeDay: tick.mission_day,
      liveTicks: [...state.liveTicks.slice(-3599), tick],
    })),

  setActiveDay: (day) => set({ activeDay: day }),

  setDelayProfile: (delayProfile) => set({ delayProfile }),

  setPlaybackSpeed: (playbackSpeed) => set({ playbackSpeed }),

  setPlaying: (isPlaying) => set({ isPlaying }),

  injectFault: (fault) =>
    set((state) => ({
      injectedFaults: state.injectedFaults.includes(fault)
        ? state.injectedFaults
        : [...state.injectedFaults, fault],
    })),

  reset: () => set({ ...initialState }),
}));
