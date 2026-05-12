"""
Screen Recorder — Entry Point
A minimal, free screen recorder for Windows.
Start / Pause / Stop → MP4 (H.264, no audio).
"""

import sys

from PyQt6.QtWidgets import QApplication

from src.ui.main_window import RecorderWindow
from src.ui.tray_icon import TrayIcon


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # Keep running in tray

    # Main floating widget
    window = RecorderWindow()
    window.show()

    # System tray
    tray = TrayIcon(window)
    tray.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
