"""
Data collection screen.

Collect and manage incoming data from this screen.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QElapsedTimer, Signal, Qt, QTimer
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from realtime_py.utils.tokenization_functions import FUNCTIONS
from realtime_py.utils.metronome import Metronome
from realtime_py.utils.midi_input_receiver import MidiInputReceiver
from realtime_py.utils.midi_ports import list_midi_input_port_names
from realtime_py.ui import constants
from realtime_py.ui.widgets.note_on_log import NoteOnLogWidget
from realtime_py.ui.widgets.piano_roll import PianoRollModel, PianoRollWidget
from realtime_py.utils.beat_clock import BeatClock


class DataCollectionScreen(QWidget):
    go_to_jamming_mode = Signal()
    midi_message_received = Signal(bytes)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        title = QLabel("Data collection")
        title.setObjectName("screenTitle")

        self._bpm_counter = QLabel("")
        self._bpm_counter.setObjectName("bpmCounter")
        self._bpm_counter.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self._recording_timer_label = QLabel("—")
        self._recording_timer_label.setObjectName("recordingTimerLabel")
        self._recording_timer_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )

        top_right = QVBoxLayout()
        top_right.setSpacing(2)
        top_right.addWidget(self._bpm_counter)
        top_right.addWidget(self._recording_timer_label)
        top_right_w = QWidget()
        top_right_w.setLayout(top_right)

        top_row = QHBoxLayout()
        top_row.addWidget(title)
        top_row.addStretch()
        top_row.addWidget(top_right_w)

        self._recording_wall_clock = QElapsedTimer()
        self._is_recording = False

        description = QLabel("Collect and manage incoming data from this screen.")
        description.setWordWrap(True)

        self._tempo_spin = QSpinBox()
        self._tempo_spin.setRange(20, 300)
        self._tempo_spin.setValue(120)
        self._tempo_spin.setSuffix(" BPM")
        self._tempo_spin.setObjectName("tempoSpin")

        tempo_row = QHBoxLayout()
        tempo_row.addWidget(QLabel("Tempo"))
        tempo_row.addWidget(self._tempo_spin)
        tempo_row.addStretch()

        self._metronome = Metronome(self)
        self._tempo_spin.valueChanged.connect(self._metronome.set_bpm)

        self._midi_receiver = MidiInputReceiver(self)
        self._midi_receiver.message_received.connect(
            self._handle_midi_input,
            Qt.ConnectionType.QueuedConnection,
        )

        self._recording_btn = QPushButton("Start recording")
        self._recording_btn.setCheckable(True)
        self._recording_btn.setObjectName("recordingButton")
        self._recording_btn.toggled.connect(self._on_recording_toggled)

        recording_row = QHBoxLayout()
        recording_row.addWidget(self._recording_btn)
        recording_row.addStretch()

        self._midi_port_names: list[str] = []
        self._midi_combo = QComboBox()
        self._midi_combo.setObjectName("midiInputCombo")
        self._midi_combo.setMinimumWidth(280)

        self._midi_refresh = QPushButton("Refresh")
        self._midi_refresh.setObjectName("midiRefreshButton")
        self._midi_refresh.clicked.connect(self._refresh_midi_inputs)

        midi_row = QHBoxLayout()
        midi_row.addWidget(QLabel("MIDI input"))
        midi_row.addWidget(self._midi_combo, stretch=1)
        midi_row.addWidget(self._midi_refresh)

        self._tokenize_combo = QComboBox()
        self._tokenize_combo.setObjectName("tokenizeFunctionCombo")
        for name in sorted(FUNCTIONS):
            self._tokenize_combo.addItem(name)

        tokenize_row = QHBoxLayout()
        tokenize_row.addWidget(QLabel("Tokenize function"))
        tokenize_row.addWidget(self._tokenize_combo, stretch=1)
        tokenize_row.addStretch()

        self._export_folder_edit = QLineEdit()
        self._export_folder_edit.setObjectName("notesExportFolderEdit")
        self._export_folder_edit.setPlaceholderText(
            f"Choose folder (saves {constants.NOTE_EXPORT_FILENAME}_YYYYMMDD_HHMMSS.txt)…",
        )
        self._export_folder_edit.editingFinished.connect(self._persist_export_folder_from_field)

        self._export_browse_btn = QPushButton("Choose folder…")
        self._export_browse_btn.setObjectName("notesExportBrowseButton")
        self._export_browse_btn.clicked.connect(self._browse_export_folder)

        export_row = QHBoxLayout()
        export_row.addWidget(QLabel("Save notes folder"))
        export_row.addWidget(self._export_folder_edit, stretch=1)
        export_row.addWidget(self._export_browse_btn)

        self._load_saved_export_path()

        self._refresh_midi_inputs()

        self._beat_clock = BeatClock(self._tempo_spin.value())
        self._midi_running_status: int | None = None
        self._piano_model = PianoRollModel(beats_to_traverse=constants.PIANO_ROLL_BEATS_TO_TRAVERSE)
        self._piano_roll = PianoRollWidget(self._piano_model, self._beat_clock)
        self._tempo_spin.valueChanged.connect(self._piano_roll.set_bpm)

        self._piano_roll_tick_stride = max(
            1,
            round(1000.0 / constants.PIANO_ROLL_FPS / constants.UI_MAIN_TIMER_INTERVAL_MS),
        )
        self._bpm_label_tick_stride = max(
            1,
            round(constants.BPM_COUNTER_REFRESH_MS / constants.UI_MAIN_TIMER_INTERVAL_MS),
        )
        self._main_tick_i = 0

        self._ui_timer = QTimer(self)
        self._ui_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._ui_timer.setInterval(constants.UI_MAIN_TIMER_INTERVAL_MS)
        self._ui_timer.timeout.connect(self._on_ui_main_tick)
        self._ui_timer.start()
        self._update_bpm_counter()

        piano_scroll = QScrollArea()
        piano_scroll.setWidgetResizable(True)
        piano_scroll.setObjectName("pianoRollScroll")
        piano_scroll.setWidget(self._piano_roll)

        self._note_on_log = NoteOnLogWidget(self)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setObjectName("dataCollectionSplitter")
        splitter.setChildrenCollapsible(False)
        splitter.addWidget(piano_scroll)
        splitter.addWidget(self._note_on_log)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([900, 380])

        nav = QPushButton("Go to jamming mode")
        nav.setObjectName("navButton")
        nav.clicked.connect(self.go_to_jamming_mode.emit)

        layout = QVBoxLayout(self)
        layout.addLayout(top_row)
        layout.addWidget(description)
        layout.addLayout(tempo_row)
        layout.addLayout(recording_row)
        layout.addLayout(midi_row)
        layout.addLayout(tokenize_row)
        layout.addLayout(export_row)
        layout.addWidget(splitter, stretch=1)
        layout.addStretch()
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(nav)
        layout.addLayout(row)

    def tempo_bpm(self) -> int:
        return self._tempo_spin.value()

    def midi_input_port_index(self) -> int | None:
        if not self._midi_port_names:
            return None
        idx = self._midi_combo.currentIndex()
        if idx < 0 or idx >= len(self._midi_port_names):
            return None
        return idx

    def midi_input_port_name(self) -> str | None:
        idx = self.midi_input_port_index()
        if idx is None:
            return None
        return self._midi_port_names[idx]

    def tokenize_function_key(self) -> str:
        """Which tokenization function to use."""
        return self._tokenize_combo.currentText()

    def tokenize_function(self):
        """Callable for the selected tokenization function."""
        return FUNCTIONS[self.tokenize_function_key()]

    def ingest_midi_message(self, message: bytes, *, beat: float | None = None) -> None:
        """Process a raw MIDI message."""
        b = beat if beat is not None else self._beat_clock.now_beats()
        if not message:
            return

        first = message[0]
        if first & 0x80:
            if 0x80 <= first <= 0xEF:
                self._midi_running_status = int(first)
            elif first >= 0xF0:
                self._midi_running_status = None

        if first & 0x80:
            raw = message
        else:
            if self._midi_running_status is None:
                return
            raw = bytes([self._midi_running_status]) + message

        if len(raw) < 3:
            return
        status = raw[0] & 0xF0
        note = int(raw[1])
        vel = int(raw[2])

        is_note_on = (status == 0x90) and (vel > 0)
        is_note_off = (status == 0x80) or ((status == 0x90) and (vel == 0))

        if is_note_off and self._is_recording:
            t_release = self._recording_wall_clock.elapsed() / 1000.0
            self._note_on_log.finalize_note_off(note, t_release)

        if is_note_on:
            self._piano_model.add_note_on(note=note, velocity=vel, beat=b)
            if self._is_recording:
                t_onset = self._recording_wall_clock.elapsed() / 1000.0
                self._note_on_log.append_note_on(note, vel, t_onset)

    def _handle_midi_input(self, message: bytes) -> None:
        """Handle a raw MIDI message received from RtMidi."""
        self.midi_message_received.emit(message)
        self.ingest_midi_message(message)

    def _refresh_midi_inputs(self) -> None:
        self._midi_combo.clear()
        self._midi_port_names = list_midi_input_port_names()
        if not self._midi_port_names:
            self._midi_combo.addItem("(No MIDI inputs detected)")
            self._midi_combo.setEnabled(False)
        else:
            self._midi_combo.setEnabled(True)
            for name in self._midi_port_names:
                self._midi_combo.addItem(name)

    def _on_recording_toggled(self, checked: bool) -> None:
        if checked:
            self._midi_running_status = None
            self._note_on_log.clear()
            self._recording_wall_clock.restart()
            self._is_recording = True
            self._update_recording_timer()
            self._beat_clock.reset()
            self._update_bpm_counter()
            self._metronome.set_bpm(self._tempo_spin.value())
            self._metronome.start()
            port = self.midi_input_port_index()
            if port is not None:
                try:
                    self._midi_receiver.start(port)
                except Exception as e:
                    QMessageBox.warning(self, "MIDI input", f"Could not open MIDI input:\n{e}")
            self._recording_btn.setText("Stop recording")
        else:
            self._metronome.stop()
            self._midi_receiver.stop()
            self._midi_running_status = None
            self._is_recording = False
            self._recording_timer_label.setText("—")
            self._save_notes_to_file()
            self._recording_btn.setText("Start recording")

    def _update_bpm_counter(self) -> None:
        bpm = self._tempo_spin.value()
        beat = self._beat_clock.now_beats()
        self._bpm_counter.setText(f"{bpm} BPM  |  beat {beat:0.2f}")

    def _update_recording_timer(self) -> None:
        if not self._is_recording:
            return
        sec = self._recording_wall_clock.elapsed() / 1000.0
        d = constants.RECORDING_TIME_DECIMALS
        self._recording_timer_label.setText(f"{sec:.{d}f} s")

    def _load_saved_export_path(self) -> None:
        store = constants.EXPORT_PATH_STORE_FILE
        if not store.is_file():
            return
        try:
            text = store.read_text(encoding="utf-8").strip()
        except OSError:
            return
        for line in text.splitlines():
            line = line.strip()
            if line:
                self._export_folder_edit.setText(line)
                break

    def _write_folder_store(self, absolute_folder: str) -> None:
        path = Path(absolute_folder).expanduser()
        try:
            resolved = str(path.resolve())
        except OSError:
            resolved = str(path)
        constants.EXPORT_PATH_STORE_DIR.mkdir(parents=True, exist_ok=True)
        constants.EXPORT_PATH_STORE_FILE.write_text(resolved + "\n", encoding="utf-8")

    def _persist_export_folder_from_field(self) -> None:
        path = self._export_folder_edit.text().strip()
        if path:
            self._write_folder_store(path)

    def _browse_start_directory(self) -> str:
        raw = self._export_folder_edit.text().strip()
        if not raw:
            return str(Path.home())
        p = Path(raw).expanduser()
        if p.is_dir():
            return str(p)
        if p.is_file():
            return str(p.parent)
        return str(p.parent) if p.suffix else str(p)

    def _browse_export_folder(self) -> None:
        start = self._browse_start_directory()
        path = QFileDialog.getExistingDirectory(self, "Folder for tokenized notes", start)
        if path:
            self._export_folder_edit.setText(path)
            self._write_folder_store(path)

    def _save_notes_to_file(self) -> None:
        notes = self._note_on_log.all_notes
        if not notes:
            return
        folder_str = self._export_folder_edit.text().strip()
        if not folder_str:
            QMessageBox.information(
                self,
                "Save notes",
                "Choose an export folder before recording, or use Choose folder.",
            )
            return
        key = self.tokenize_function_key()
        if key not in FUNCTIONS:
            QMessageBox.warning(self, "Save notes", f"Unknown tokenize function: {key!r}")
            return
        tokenize_function = FUNCTIONS[key]
        tokens = tokenize_function(notes)
        folder = Path(folder_str).expanduser()
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            QMessageBox.warning(self, "Save notes", f"Could not create folder:\n{e}")
            return
        out_path = folder / self._get_export_filename()
        try:
            with out_path.open("w", encoding="utf-8") as f:
                for token in tokens:
                    f.write(f"{token}\n")
        except OSError as e:
            QMessageBox.warning(self, "Save notes", f"Could not write file:\n{e}")

    def _on_ui_main_tick(self) -> None:
        self._metronome.tick()

        self._main_tick_i += 1
        if self._is_recording:
            self._update_recording_timer()
        if self._main_tick_i % self._piano_roll_tick_stride == 0:
            self._piano_roll.update()
        if self._main_tick_i % self._bpm_label_tick_stride == 0:
            self._update_bpm_counter()

    def _get_export_filename(self) -> str:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{constants.NOTE_EXPORT_FILENAME}_{stamp}.txt"
