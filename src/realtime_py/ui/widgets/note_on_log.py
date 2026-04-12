"""Table of incoming MIDI note-on events with onset time and duration."""

from __future__ import annotations

from collections import defaultdict
from typing import TypedDict

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from realtime_py.ui import constants


class FinalizedNoteDict(TypedDict):
    note: int
    velocity: int
    onset_time_s: float
    onset_dur_s: float


class NoteOnLogWidget(QWidget):
    """Note / velocity / onset time (s) / onset duration (s); duration filled on note-off."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("noteOnLogPanel")
        self.setMinimumWidth(constants.NOTE_ON_LOG_PANEL_MIN_WIDTH_PX)

        self._pending: dict[int, list[tuple[int, float, int]]] = defaultdict(list)

        self.all_notes: list[FinalizedNoteDict] = []

        title = QLabel("Note on")
        title.setObjectName("noteOnLogTitle")

        self._table = QTableWidget(0, 4)
        self._table.setObjectName("noteOnLogTable")
        self._table.setHorizontalHeaderLabels(
            ["Note", "Velocity", "Onset time (s)", "Onset duration (s)"],
        )
        hdr = self._table.horizontalHeader()
        for col in range(4):
            hdr.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)
        self._table.verticalHeader().setVisible(False)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setAlternatingRowColors(True)
        self._table.setShowGrid(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(title)
        layout.addWidget(self._table, stretch=1)

    def append_note_on(self, note: int, velocity: int, onset_time_s: float) -> None:
        row = self._table.rowCount()
        self._table.insertRow(row)

        n_item = QTableWidgetItem(str(int(note)))
        v_item = QTableWidgetItem(str(int(velocity)))
        t_item = QTableWidgetItem(f"{onset_time_s:.{constants.ONSET_TIME_DECIMALS}f}")
        d_item = QTableWidgetItem("—")
        for it in (n_item, v_item, t_item, d_item):
            it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self._table.setItem(row, 0, n_item)
        self._table.setItem(row, 1, v_item)
        self._table.setItem(row, 2, t_item)
        self._table.setItem(row, 3, d_item)

        self._pending[int(note)].append((row, float(onset_time_s), int(velocity)))

        max_rows = constants.NOTE_ON_LOG_MAX_ROWS
        while self._table.rowCount() > max_rows:
            self._trim_oldest_row()

        self._table.scrollToBottom()

    def finalize_note_off(self, note: int, release_time_s: float) -> None:
        stack = self._pending.get(int(note))
        if not stack:
            return
        row, t0, velocity = stack.pop()
        if not stack:
            del self._pending[int(note)]
        dur = max(0.0, float(release_time_s) - t0)
        item = self._table.item(row, 3)
        if item is not None:
            item.setText(f"{dur:.{constants.ONSET_DURATION_DECIMALS}f}")

        self.all_notes.append(
            FinalizedNoteDict(
                note=int(note),
                velocity=int(velocity),
                onset_time_s=float(t0),
                onset_dur_s=float(dur),
            )
        )

    def _trim_oldest_row(self) -> None:
        for note, stack in list(self._pending.items()):
            new_stack: list[tuple[int, float, int]] = []
            for r, t0, vel in stack:
                if r == 0:
                    continue
                new_stack.append((r - 1, t0, vel))
            if new_stack:
                self._pending[note] = new_stack
            else:
                del self._pending[note]
        self._table.removeRow(0)

    def clear(self) -> None:
        self._table.setRowCount(0)
        self._pending.clear()
        self.all_notes.clear()