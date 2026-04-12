"""MIDI input port discovery (RtMidi)."""

from __future__ import annotations

import importlib
from typing import Any


def _midi_in_class() -> Any:
    """Resolve the RtMidi input class from the installed `python-rtmidi` wheel."""
    try:
        rtmidi = importlib.import_module("rtmidi")
    except ImportError as e:
        msg = "Install python-rtmidi: pip install python-rtmidi"
        raise ImportError(msg) from e

    for name in ("MidiIn", "RtMidiIn"):
        cls = getattr(rtmidi, name, None)
        if cls is not None:
            return cls

    raise ImportError(
        "The installed 'rtmidi' module is not from python-rtmidi (no MidiIn). "
        "Fix: pip uninstall rtmidi -y && pip install python-rtmidi"
    )


def list_midi_input_port_names() -> list[str]:
    """Return available MIDI input port names, in RtMidi order."""
    midi_in = _midi_in_class()()
    return list(midi_in.get_ports())
