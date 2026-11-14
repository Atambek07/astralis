"""Контроллер воспроизведения 1-Гц потока и инъекции What-If отказов.

Поддерживает скорость 1x / 10x / 60x, паузу, seek и сброс.
Реализация принадлежит Backend-agent (SPEC 2).
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from typing import Literal

from .schemas import StreamTick

PlaybackSpeed = Literal[1, 10, 60]
FaultType = Literal["SPE", "CDRA_CO2_FAULT", "SLAM_SHIFT", "MISSED_ARED"]


@dataclass
class FaultInjection:
    """Описывает активную инъекцию отказа."""

    fault_type: FaultType
    magnitude: float = 1.0
    started_at_tick: int = 0


@dataclass
class StreamManager:
    """Проигрыватель офлайн-потока телеметрии.

    Один экземпляр на процесс; состояние не персистится.
    """

    ticks: list[StreamTick]
    speed: PlaybackSpeed = 1
    cursor: int = 0
    playing: bool = False
    active_faults: list[FaultInjection] = field(default_factory=list)

    def load(self, ticks: Iterable[StreamTick]) -> None:
        """Загрузить 3 600 тиков и сбросить курсор."""
        raise NotImplementedError("SPEC 2: implement stream load.")

    def play(self) -> None:
        """Запустить воспроизведение."""
        raise NotImplementedError("SPEC 2: implement play.")

    def pause(self) -> None:
        """Поставить воспроизведение на паузу."""
        raise NotImplementedError("SPEC 2: implement pause.")

    def seek(self, tick_index: int) -> None:
        """Перейти к конкретному тику (0..3599)."""
        raise NotImplementedError("SPEC 2: implement seek.")

    def set_speed(self, speed: PlaybackSpeed) -> None:
        """Установить скорость 1x, 10x или 60x."""
        raise NotImplementedError("SPEC 2: implement speed change.")

    def inject_fault(self, fault_type: FaultType, magnitude: float = 1.0) -> None:
        """Включить имитацию отказа (SPE, CDRA, slam shift, missed ARED)."""
        raise NotImplementedError("SPEC 2: implement fault injection.")

    def reset(self) -> None:
        """Сбросить курсор и все инъекции."""
        raise NotImplementedError("SPEC 2: implement reset.")

    def apply_faults(self, tick: StreamTick) -> StreamTick:
        """Наложить активные отказы на тик и вернуть новый StreamTick."""
        raise NotImplementedError("SPEC 2: implement fault overlay.")

    def current(self) -> StreamTick | None:
        """Вернуть текущий тик или None в конце потока."""
        raise NotImplementedError("SPEC 2: implement current tick.")

    def iter_live(self) -> Iterator[StreamTick]:
        """Генератор тиков с учётом скорости для SSE-эндпоинта."""
        raise NotImplementedError("SPEC 2: implement live iterator.")
