"""
System tray icon with right-click context menu.
Provides Start/Pause/Stop/Exit without the floating window.
"""

import sys
from pathlib import Path

from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication

from src.ui.main_window import RecorderWindow


def _get_icon_path() -> Path:
    """Get path to the bundled icon file."""
    if getattr(sys, 'frozen', False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).parent.parent.parent
    return base / "assets" / "icon.png"


class TrayIcon(QSystemTrayIcon):
    """System tray integration for the screen recorder."""

    def __init__(self, window: RecorderWindow):
        super().__init__()
        self._window = window

        # Use bundled icon, fall back to generated one
        icon_path = _get_icon_path()
        if icon_path.exists():
            self.setIcon(QIcon(str(icon_path)))
        else:
            self.setIcon(self._create_icon())
        self.setToolTip("Screen Recorder")

        # Context menu
        menu = QMenu()

        self._start_action = QAction("▶ Start Recording", self)
        self._start_action.triggered.connect(self._window.start_recording)
        menu.addAction(self._start_action)

        self._pause_action = QAction("⏸ Pause", self)
        self._pause_action.triggered.connect(self._window.pause_recording)
        menu.addAction(self._pause_action)

        self._stop_action = QAction("⏹ Stop", self)
        self._stop_action.triggered.connect(self._window.stop_recording)
        menu.addAction(self._stop_action)

        menu.addSeparator()

        show_action = QAction("Show Window", self)
        show_action.triggered.connect(self._show_window)
        menu.addAction(show_action)

        menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self._exit_app)
        menu.addAction(exit_action)

        self.setContextMenu(menu)
        self.activated.connect(self._on_activated)

    def _create_icon(self) -> QIcon:
        """Create a simple red circle icon for the tray."""
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor(0, 0, 0, 0))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#e94560"))
        painter.setPen(QColor("#e94560"))
        painter.drawEllipse(4, 4, 24, 24)
        painter.end()
        return QIcon(pixmap)

    def _show_window(self):
        self._window.show()
        self._window.raise_()
        self._window.activateWindow()

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_window()

    def _exit_app(self):
        self._window.stop_recording()
        QApplication.quit()
