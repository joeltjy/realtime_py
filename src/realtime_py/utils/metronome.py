"""Simple metronome click using Qt Multimedia."""

from __future__ import annotations

import math
import os
import struct
import tempfile
import wave
from pathlib import Path

from PySide6.QtCore import QObject, QElapsedTimer, Signal, QUrl
from PySide6.QtMultimedia import QSoundEffect

_click_wav_path: Path | None = None


def _ensure_click_wav() -> Path:
    global _click_wav_path
    if _click_wav_path is not None and _click_wav_path.is_file():
        return _click_wav_path

    fd, raw_path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    path = Path(raw_path)

    sample_rate = 44_100
    duration_s = 0.055
    freq = 1000.0
    n_samples = int(sample_rate * duration_s)
    frames = bytearray()
    for i in range(n_samples):
        t = i / sample_rate
        env = math.exp(-t * 75.0)
        sample = int(32_767 * 0.28 * env * math.sin(2 * math.pi * freq * t))
        sample = max(-32_767, min(32_766, sample))
        frames.extend(struct.pack("<h", sample))

    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(bytes(frames))

    _click_wav_path = path
    return path


class Metronome(QObject):
    """Plays clicks on each beat; driven by `tick()` from a shared UI main timer."""

    beat = Signal()
    """Emitted once per audible click (including the immediate click on ``start()``)."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._bpm = 120
        self._sound = QSoundEffect(self)
        self._sound.setSource(QUrl.fromLocalFile(str(_ensure_click_wav())))
        self._sound.setVolume(0.4)

        self._running = False
        self._accumulator_ms = 0.0
        self._elapsed = QElapsedTimer()

    def set_bpm(self, bpm: int) -> None:
        self._bpm = max(1, bpm)
        if self._running:
            self._accumulator_ms = 0.0

    def start(self) -> None:
        self._running = True
        self._accumulator_ms = 0.0
        self._elapsed.restart()
        self._play_click()

    def stop(self) -> None:
        self._running = False
        self._accumulator_ms = 0.0

    def is_active(self) -> bool:
        return self._running

    def tick(self) -> None:
        """Call once per UI main timer fire."""
        if not self._running:
            return
        delta = float(self._elapsed.restart())
        self._accumulator_ms += delta
        interval = 60_000.0 / self._bpm
        while self._accumulator_ms >= interval:
            self._accumulator_ms -= interval
            self._play_click()

    def _play_click(self) -> None:
        self._sound.play()
        self.beat.emit()
