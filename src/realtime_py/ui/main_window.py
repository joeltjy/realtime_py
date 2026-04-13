"""Main application window with stacked screens."""

from PySide6.QtWidgets import QMainWindow, QStackedWidget, QWidget

from realtime_py.ui.screens import DataCollectionScreen, JammingModeScreen


class MainWindow(QMainWindow):
    """Hosts data_collection and jamming_mode views."""

    _DATA_COLLECTION_MIN = (1000, 680)
    _DATA_COLLECTION_DEFAULT = (1280, 820)
    _JAMMING_MIN = (800, 480)
    _JAMMING_DEFAULT = (1000, 640)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("realtime_py")

        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        self._data_collection = DataCollectionScreen()
        self._jamming_mode = JammingModeScreen()
        self._stack.addWidget(self._data_collection)
        self._stack.addWidget(self._jamming_mode)

        self._data_collection.go_to_jamming_mode.connect(self._show_jamming_mode)
        self._jamming_mode.go_to_data_collection.connect(self._show_data_collection)

        self._apply_stylesheet()
        self._apply_data_collection_geometry()

    def _apply_data_collection_geometry(self) -> None:
        self.setMinimumSize(*self._DATA_COLLECTION_MIN)
        self.resize(*self._DATA_COLLECTION_DEFAULT)

    def _apply_jamming_geometry(self) -> None:
        self.setMinimumSize(*self._JAMMING_MIN)
        self.resize(*self._JAMMING_DEFAULT)

    def _show_data_collection(self) -> None:
        self._apply_data_collection_geometry()
        self._stack.setCurrentWidget(self._data_collection)

    def _show_jamming_mode(self) -> None:
        self._apply_jamming_geometry()
        self._stack.setCurrentWidget(self._jamming_mode)

    def _apply_stylesheet(self) -> None:
        self.setStyleSheet(
            """
            QWidget {
                background-color: #1a1b1e;
                color: #e6e6e6;
                font-size: 14px;
            }
            QLabel#screenTitle {
                font-size: 22px;
                font-weight: 600;
                color: #f0f0f0;
            }
            QPushButton#navButton {
                background-color: #3b4252;
                color: #eceff4;
                border: 1px solid #4c566a;
                border-radius: 6px;
                padding: 10px 18px;
                min-width: 180px;
            }
            QPushButton#navButton:hover {
                background-color: #434c5e;
            }
            QPushButton#navButton:pressed {
                background-color: #2e3440;
            }
            QSpinBox#tempoSpin {
                background-color: #2e3440;
                color: #eceff4;
                border: 1px solid #4c566a;
                border-radius: 6px;
                padding: 8px 12px;
                min-width: 100px;
            }
            QSpinBox#tempoSpin:hover {
                border-color: #5e81ac;
            }
            QPushButton#recordingButton {
                background-color: #3b4d3b;
                color: #e8f5e8;
                border: 1px solid #5e8c5e;
                border-radius: 6px;
                padding: 10px 18px;
                min-width: 140px;
            }
            QPushButton#recordingButton:hover {
                background-color: #455a45;
            }
            QPushButton#recordingButton:pressed {
                background-color: #2e3d2e;
            }
            QPushButton#recordingButton:checked {
                background-color: #5c4a3a;
                border-color: #d08770;
                color: #fdf4ed;
            }
            QComboBox#midiInputCombo {
                background-color: #2e3440;
                color: #eceff4;
                border: 1px solid #4c566a;
                border-radius: 6px;
                padding: 8px 12px;
                min-width: 200px;
            }
            QComboBox#midiInputCombo:hover {
                border-color: #5e81ac;
            }
            QComboBox#midiInputCombo:disabled {
                color: #7b88a1;
            }
            QComboBox#tokenizeFunctionCombo {
                background-color: #2e3440;
                color: #eceff4;
                border: 1px solid #4c566a;
                border-radius: 6px;
                padding: 8px 12px;
                min-width: 200px;
            }
            QComboBox#tokenizeFunctionCombo:hover {
                border-color: #5e81ac;
            }
            QComboBox#jammingModelCombo {
                background-color: #2e3440;
                color: #eceff4;
                border: 1px solid #4c566a;
                border-radius: 6px;
                padding: 8px 12px;
                min-width: 200px;
            }
            QComboBox#jammingModelCombo:hover {
                border-color: #5e81ac;
            }
            QComboBox#jammingModelCombo:focus {
                border-color: #5e81ac;
            }
            QLineEdit#notesExportFolderEdit {
                background-color: #2e3440;
                color: #eceff4;
                border: 1px solid #4c566a;
                border-radius: 6px;
                padding: 8px 12px;
            }
            QLineEdit#notesExportFolderEdit:focus {
                border-color: #5e81ac;
            }
            QPushButton#notesExportBrowseButton {
                background-color: #3b4252;
                color: #eceff4;
                border: 1px solid #4c566a;
                border-radius: 6px;
                padding: 8px 14px;
            }
            QPushButton#notesExportBrowseButton:hover {
                background-color: #434c5e;
            }
            QPushButton#midiRefreshButton {
                background-color: #3b4252;
                color: #eceff4;
                border: 1px solid #4c566a;
                border-radius: 6px;
                padding: 8px 14px;
            }
            QPushButton#midiRefreshButton:hover {
                background-color: #434c5e;
            }
            QScrollArea#pianoRollScroll {
                border: 1px solid #2b303b;
                border-radius: 8px;
                background-color: #15161a;
            }
            QLabel#bpmCounter {
                color: #a7b0c5;
                font-size: 13px;
            }
            QLabel#recordingTimerLabel {
                color: #8fbcbb;
                font-size: 14px;
                font-weight: 600;
            }
            QLabel#noteOnLogTitle {
                font-size: 15px;
                font-weight: 600;
                color: #d8dee9;
            }
            QTableWidget#noteOnLogTable {
                background-color: #15161a;
                alternate-background-color: #1c1e24;
                gridline-color: #2b303b;
                border: 1px solid #2b303b;
                border-radius: 8px;
            }
            QTableWidget#noteOnLogTable::item {
                padding: 4px;
            }
            QTableWidget#noteOnLogTable QHeaderView::section {
                background-color: #2e3440;
                color: #eceff4;
                padding: 6px;
                border: none;
                border-bottom: 1px solid #4c566a;
            }
            QSplitter#dataCollectionSplitter::handle:horizontal {
                width: 6px;
                background-color: #2b303b;
                margin: 2px 0;
                border-radius: 2px;
            }
            QSplitter#dataCollectionSplitter::handle:horizontal:hover {
                background-color: #5e81ac;
            }
            QSplitter#jammingSplitter::handle:horizontal {
                width: 6px;
                background-color: #2b303b;
                margin: 2px 0;
                border-radius: 2px;
            }
            QSplitter#jammingSplitter::handle:horizontal:hover {
                background-color: #5e81ac;
            }
            """
        )
