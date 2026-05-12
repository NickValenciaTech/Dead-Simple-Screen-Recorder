"""
Floating always-on-top widget with Start/Pause/Stop buttons.
Frameless, draggable, minimal footprint.
"""

from pathlib import Path

from PyQt6.QtCore import Qt, QPoint, QTimer
from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
)

from src.recorder import ScreenRecorder
from src.ui.styles import DARK_THEME


class RecorderWindow(QWidget):
    """Main floating recorder widget."""

    def __init__(self):
        super().__init__()
        self._recorder = ScreenRecorder()
        self._drag_pos: QPoint | None = None
        self._blink_state = False

        self._init_ui()
        self._init_timer()

    def _init_ui(self):
        # Frameless, always on top, tool window (no taskbar entry)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setStyleSheet(DARK_THEME)
        self.setFixedSize(330, 100)

        # Layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(16, 12, 16, 12)
        main_layout.setSpacing(8)

        # Button row
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(16)

        self._start_btn = QPushButton("●")
        self._start_btn.setObjectName("startBtn")
        self._start_btn.setToolTip("Start Recording")
        self._start_btn.clicked.connect(self._on_start)

        self._pause_btn = QPushButton("❚❚")
        self._pause_btn.setObjectName("pauseBtn")
        self._pause_btn.setToolTip("Pause / Resume")
        self._pause_btn.setEnabled(False)
        self._pause_btn.clicked.connect(self._on_pause)

        self._stop_btn = QPushButton("■")
        self._stop_btn.setObjectName("stopBtn")
        self._stop_btn.setToolTip("Stop Recording")
        self._stop_btn.setEnabled(False)
        self._stop_btn.clicked.connect(self._on_stop)

        self._exit_btn = QPushButton("✕")
        self._exit_btn.setObjectName("exitBtn")
        self._exit_btn.setToolTip("Exit")
        self._exit_btn.clicked.connect(self._on_exit)

        btn_layout.addWidget(self._start_btn)
        btn_layout.addWidget(self._pause_btn)
        btn_layout.addWidget(self._stop_btn)
        btn_layout.addWidget(self._exit_btn)

        # Status label
        self._status_label = QLabel("Ready")
        self._status_label.setObjectName("statusLabel")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addLayout(btn_layout)
        main_layout.addWidget(self._status_label)
        self.setLayout(main_layout)

        # Position in top-right corner of screen
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(geo.width() - self.width() - 20, 20)

    def _init_timer(self):
        """Timer for blinking recording indicator."""
        self._blink_timer = QTimer(self)
        self._blink_timer.timeout.connect(self._blink_indicator)
        self._blink_timer.setInterval(500)

    # --- Button handlers ---

    def _on_start(self):
        """Start recording."""
        try:
            filepath = self._recorder.start()
            self._start_btn.setEnabled(False)
            self._pause_btn.setEnabled(True)
            self._stop_btn.setEnabled(True)
            self._status_label.setText("🔴 Recording...")
            self._blink_timer.start()
        except FileNotFoundError:
            self._status_label.setText("FFmpeg not found! Run: winget install FFmpeg")
        except Exception as e:
            msg = str(e)[:40]
            self._status_label.setText(f"Error: {msg}")

    def _on_pause(self):
        """Toggle pause."""
        self._recorder.pause()
        if self._recorder.is_paused:
            self._status_label.setText("⏸ Paused")
            self._blink_timer.stop()
            self._status_label.setStyleSheet("")
        else:
            self._status_label.setText("🔴 Recording...")
            self._blink_timer.start()

    def _on_stop(self):
        """Stop recording."""
        filepath = self._recorder.stop()
        self._start_btn.setEnabled(True)
        self._pause_btn.setEnabled(False)
        self._stop_btn.setEnabled(False)
        self._blink_timer.stop()
        self._status_label.setStyleSheet("")
        if filepath:
            self._status_label.setText(f"Saved: {filepath.name}")
        else:
            self._status_label.setText("Ready")

    def _on_exit(self):
        """Stop recording if active and quit the app."""
        if self._recorder.is_recording:
            self._recorder.stop()
        from PyQt6.QtWidgets import QApplication
        QApplication.quit()

    def _blink_indicator(self):
        """Blink the window border red while recording."""
        self._blink_state = not self._blink_state
        if self._blink_state:
            self.setStyleSheet(DARK_THEME + "\nQWidget { border: 2px solid #e94560; }")
        else:
            self.setStyleSheet(DARK_THEME)

    # --- Dragging support ---

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    # --- Public API for tray icon ---

    def start_recording(self):
        if not self._recorder.is_recording:
            self._on_start()

    def pause_recording(self):
        if self._recorder.is_recording:
            self._on_pause()

    def stop_recording(self):
        if self._recorder.is_recording:
            self._on_stop()

    def set_output_dir(self, path: str):
        self._recorder.output_dir = Path(path)
        self._recorder.output_dir.mkdir(parents=True, exist_ok=True)

    def closeEvent(self, event):
        """Ensure recording stops on close."""
        if self._recorder.is_recording:
            self._recorder.stop()
        event.accept()
