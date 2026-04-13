"""
Tokenization functions for data collection.

Take in a list of FinalizedNoteDicts and tokenize them.
"""

from __future__ import annotations

from realtime_py.ui.widgets.note_on_log import FinalizedNoteDict

def amt_tokenize(notes: list[FinalizedNoteDict], include_velocity: bool = True) -> list[int]:
    """
    Tokenize the notes into a list of tokens.

    Args:
        notes: List of finalized notes.
        include_velocity: Whether to include the velocity in the tokens.
    """
    tokens = []
    for note in notes:
        tokens.append(int(100*note["onset_time_s"]))
        tokens.append(int(100*note["onset_dur_s"]))
        tokens.append(note["note"])
        if include_velocity:    
            tokens.append(note["velocity"])
    return tokens


FUNCTIONS = {
    "AMT_TOKENIZE": amt_tokenize,
}