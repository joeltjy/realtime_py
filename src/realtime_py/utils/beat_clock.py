"""Wall-clock beat position from BPM (shared by data collection, jamming, piano roll)."""

from __future__ import annotations

from PySide6.QtCore import QElapsedTimer


class BeatClock:
    """Elapsed wall time converted to fractional beats using the current BPM."""

    def __init__(self, bpm: int) -> None:
        self._bpm = max(1, bpm)
        self._t0 = QElapsedTimer()
        self._t0.start()

    def reset(self) -> None:
        """Tare the clock so :meth:`now_beats` returns ``0.0`` at this instant."""
        self._t0.restart()

    def set_bpm(self, bpm: int) -> None:
        self._bpm = max(1, bpm)

    def bpm(self) -> int:
        return self._bpm

    def now_beats(self) -> float:
        seconds = self._t0.elapsed() / 1000.0
        return seconds * (self._bpm / 60.0)
