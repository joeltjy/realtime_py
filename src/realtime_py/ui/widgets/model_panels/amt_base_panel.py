"""Jamming controls for the AMT base model."""

from __future__ import annotations

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class AmtBaseModelPanel(QWidget):
    """Model-specific settings shown when AMT base is selected in jamming mode."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(
            QLabel("AMT base: add controls here (weights path, device, …)."),
        )
        layout.addStretch()
