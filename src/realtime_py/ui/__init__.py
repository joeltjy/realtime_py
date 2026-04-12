"""PySide desktop UI."""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from realtime_py.ui.main_window import MainWindow


def run_application() -> int:
    """Start the Qt event loop and show the main window."""
    app = QApplication(sys.argv)
    app.setApplicationName("realtime_py")
    app.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)

    window = MainWindow()
    window.show()

    return app.exec()
