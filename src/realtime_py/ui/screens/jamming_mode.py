"""Jamming mode screen."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class JammingModeScreen(QWidget):
    """Jamming / interference workflow."""

    go_to_data_collection = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        title = QLabel("Jamming mode")
        title.setObjectName("screenTitle")

        hint = QLabel("Configure and run jamming from this screen.")
        hint.setWordWrap(True)

        nav = QPushButton("Back to data collection")
        nav.setObjectName("navButton")
        nav.clicked.connect(self.go_to_data_collection.emit)

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(hint)
        layout.addStretch()
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(nav)
        layout.addLayout(row)
