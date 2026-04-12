"""Sliding piano roll visualization driven by a beat-based model."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from PySide6.QtCore import QElapsedTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtCore import QSize
from PySide6.QtWidgets import QSizePolicy, QWidget

from realtime_py.ui import constants


@dataclass(frozen=True, slots=True)
class NotePoint:
    note: int
    beat: float
    velocity: int


class BeatClock:
    """Convert wall time into beats using the current BPM."""

    def __init__(self, bpm: int) -> None:
        self._bpm = max(1, bpm)
        self._t0 = QElapsedTimer()
        self._t0.start()

    def reset(self) -> None:
        self._t0.restart()

    def set_bpm(self, bpm: int) -> None:
        self._bpm = max(1, bpm)

    def bpm(self) -> int:
        return self._bpm

    def now_beats(self) -> float:
        seconds = self._t0.elapsed() / 1000.0
        return seconds * (self._bpm / 60.0)


class PianoRollModel:
    """Holds recent note-on points in beat time for the piano roll."""

    def __init__(self, *, beats_to_traverse: float) -> None:
        self._beats_to_traverse = float(beats_to_traverse)
        self._points: deque[NotePoint] = deque()

    @property
    def beats_to_traverse(self) -> float:
        return self._beats_to_traverse

    def set_beats_to_traverse(self, beats: float) -> None:
        self._beats_to_traverse = max(0.25, float(beats))

    def add_note_on(self, *, note: int, velocity: int, beat: float) -> None:
        if note < constants.PIANO_MIDI_MIN_NOTE or note > constants.PIANO_MIDI_MAX_NOTE:
            return

        self._points.append(NotePoint(note=note, velocity=velocity, beat=float(beat)))

    def prune(self, *, current_beat: float) -> None:
        min_beat = float(current_beat) - self._beats_to_traverse
        while self._points and self._points[0].beat < min_beat:
            self._points.popleft()

    def points(self) -> list[NotePoint]:
        return list(self._points)


class PianoRollWidget(QWidget):
    """Draws 88 rows and slides note points from right to left over N beats."""

    def __init__(self, model: PianoRollModel, clock: BeatClock, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._model = model
        self._clock = clock

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(self._content_height())

    def _content_height(self) -> int:
        return (
            constants.PIANO_ROLL_TOP_PADDING_PX
            + constants.PIANO_KEY_COUNT * constants.PIANO_ROLL_ROW_HEIGHT_PX
            + constants.PIANO_ROLL_BOTTOM_PADDING_PX
        )

    def sizeHint(self) -> QSize:
        return QSize(900, self._content_height())

    def minimumSizeHint(self) -> QSize:
        return QSize(500, self._content_height())

    def set_bpm(self, bpm: int) -> None:
        self._clock.set_bpm(bpm)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt naming
        current = self._clock.now_beats()
        self._model.prune(current_beat=current)

        w = self.width()
        h = self.height()

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        painter.fillRect(0, 0, w, h, QColor(constants.PIANO_ROLL_BG))

        left = constants.PIANO_ROLL_LEFT_PADDING_PX
        right = w - constants.PIANO_ROLL_RIGHT_PADDING_PX
        top = constants.PIANO_ROLL_TOP_PADDING_PX
        row_h = constants.PIANO_ROLL_ROW_HEIGHT_PX

        # Horizontal row grid
        thin = QPen(QColor(constants.PIANO_ROLL_GRID))
        bold = QPen(QColor(constants.PIANO_ROLL_GRID_BOLD))
        for r in range(constants.PIANO_KEY_COUNT + 1):
            y = top + r * row_h
            painter.setPen(bold if (r % 12 == 0) else thin)
            painter.drawLine(left, y, right, y)

        # Vertical beat grid (0..beats_to_traverse)
        beats = max(0.25, self._model.beats_to_traverse)
        # draw a line every beat, bold every 4 beats
        for b in range(int(beats) + 1):
            x = left + (right - left) * (1.0 - (b / beats))
            painter.setPen(bold if (b % 4 == 0) else thin)
            painter.drawLine(int(x), top, int(x), top + constants.PIANO_KEY_COUNT * row_h)

        # Note points
        note_pen = QPen(QColor(constants.PIANO_ROLL_NOTE_ON))
        painter.setPen(note_pen)
        for p in self._model.points():
            age = current - p.beat
            if age < 0:
                continue
            if age > beats:
                continue
            x = left + (right - left) * (1.0 - (age / beats))
            row = constants.PIANO_MIDI_MAX_NOTE - p.note
            y = top + row * row_h + row_h / 2
            painter.drawPoint(int(x), int(y))

