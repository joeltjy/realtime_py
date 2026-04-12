"""Receive MIDI input on an RtMidi callback thread; forward to Qt via signals."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QObject, Signal

from realtime_py.utils.midi_ports import _midi_in_class


def _normalize_rtmidi_message(event: object) -> bytes | None:
    """Accept ``(message, deltatime)`` or a bare message list from python-rtmidi."""
    if isinstance(event, tuple) and len(event) >= 1:
        first = event[0]
        if isinstance(first, (list, tuple)) and first:
            try:
                return bytes(int(x) & 0xFF for x in first)
            except (TypeError, ValueError):
                return None
    if isinstance(event, (list, tuple)) and event:
        try:
            return bytes(int(x) & 0xFF for x in event)
        except (TypeError, ValueError):
            return None
    return None


class MidiInputReceiver(QObject):
    """Opens an input port and emits each raw MIDI message as ``bytes``."""

    message_received = Signal(bytes)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._midi_in: Any = None

    def start(self, port_index: int) -> None:
        self.stop()
        if port_index < 0:
            raise ValueError("MIDI port index must be non-negative")

        cls = _midi_in_class()
        self._midi_in = cls()
        try:
            self._midi_in.ignore_types(sysex=False, timing=False, active_sense=True)
        except Exception:
            pass
        self._midi_in.set_callback(self._rtmidi_callback)
        self._midi_in.open_port(port_index)

    def stop(self) -> None:
        if self._midi_in is None:
            return
        try:
            self._midi_in.cancel_callback()
        except Exception:
            try:
                self._midi_in.set_callback(None)
            except Exception:
                pass
        try:
            self._midi_in.close_port()
        except Exception:
            pass
        self._midi_in = None

    def _rtmidi_callback(self, event: object, data: object = None) -> None:  # noqa: ARG002
        payload = _normalize_rtmidi_message(event)
        if payload is None:
            return
        self.message_received.emit(payload)
