"""
Dark theme stylesheet for the Screen Recorder UI.
Consistent with Nick Valencia product branding.
"""

DARK_THEME = """
QWidget {
    background-color: #1a1a2e;
    color: #e0e0e0;
    font-family: "Segoe UI", sans-serif;
    font-size: 11px;
}

QPushButton {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 8px 12px;
    color: #e0e0e0;
    font-size: 16px;
    font-weight: bold;
    min-width: 50px;
    min-height: 40px;
    max-width: 60px;
}

QPushButton:hover {
    background-color: #0f3460;
    border-color: #e94560;
}

QPushButton:pressed {
    background-color: #e94560;
}

QPushButton:disabled {
    background-color: #0d1b2a;
    color: #555555;
    border-color: #1a1a2e;
}

QPushButton#startBtn {
    color: #4ecca3;
    border-color: #4ecca3;
}

QPushButton#stopBtn {
    color: #e94560;
    border-color: #e94560;
}

QPushButton#pauseBtn {
    color: #f0a500;
    border-color: #f0a500;
}

QPushButton#exitBtn {
    color: #888888;
    border-color: #555555;
}

QPushButton#exitBtn:hover {
    color: #e94560;
    border-color: #e94560;
}

QLabel#statusLabel {
    font-size: 10px;
    color: #888888;
    padding: 2px;
}
"""
