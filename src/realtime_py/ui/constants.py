"""UI constants and tuning parameters."""

from __future__ import annotations

from pathlib import Path

# Piano roll note range (88 keys)
PIANO_MIDI_MIN_NOTE = 21
PIANO_MIDI_MAX_NOTE = 108
PIANO_KEY_COUNT = 88

PIANO_ROLL_ROW_HEIGHT_PX = 8
PIANO_ROLL_RIGHT_PADDING_PX = 8
PIANO_ROLL_LEFT_PADDING_PX = 8
PIANO_ROLL_TOP_PADDING_PX = 8
PIANO_ROLL_BOTTOM_PADDING_PX = 8

UI_MAIN_TIMER_INTERVAL_MS = 10

PIANO_ROLL_FPS = 30

BPM_COUNTER_REFRESH_MS = 100

PIANO_ROLL_BEATS_TO_TRAVERSE = 8.0

PIANO_ROLL_BG = "#15161a"
PIANO_ROLL_GRID = "#2a2f3a"
PIANO_ROLL_GRID_BOLD = "#394255"
PIANO_ROLL_NOTE_ON = "#88c0d0"

# Note-on log table (right panel)
NOTE_ON_LOG_MAX_ROWS = 2000
NOTE_ON_LOG_PANEL_MIN_WIDTH_PX = 360

# Recording timer / onset display
RECORDING_TIME_DECIMALS = 1
ONSET_TIME_DECIMALS = 3
ONSET_DURATION_DECIMALS = 3

# Persisted absolute path to export **folder** (one line in ``filepath.txt``).
EXPORT_PATH_STORE_DIR = Path.home() / ".realtime_py"
EXPORT_PATH_STORE_FILE = EXPORT_PATH_STORE_DIR / "filepath.txt"

# Basename for tokenized export files: ``{NOTE_EXPORT_FILENAME}_{YYYYMMDD_HHMMSS}.txt``.
NOTE_EXPORT_FILENAME = "notes"
