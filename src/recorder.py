"""
Screen capture engine.
Grabs frames via mss, pipes them to FFmpeg for H.264 MP4 encoding.
Runs capture loop on a dedicated thread so the UI stays responsive.
"""

import os
import shutil
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path

import mss
from PIL import Image


def _get_bundle_dir() -> Path:
    """Get the directory where bundled files live.
    When running as a PyInstaller .exe, this is the temp extraction folder.
    When running from source, this is the project root.
    """
    import sys
    if getattr(sys, 'frozen', False):
        # Running as PyInstaller bundle
        return Path(sys._MEIPASS)
    else:
        # Running from source
        return Path(__file__).parent.parent


def _find_ffmpeg() -> str:
    """Locate the FFmpeg executable.
    Priority order:
      1. Bundled with the app (PyInstaller or local ffmpeg/ folder)
      2. System PATH
      3. Common Windows install locations
    """
    # 1. Check bundled location (next to exe or in PyInstaller temp)
    bundle_dir = _get_bundle_dir()
    bundled = bundle_dir / "ffmpeg" / "ffmpeg.exe"
    if bundled.exists():
        return str(bundled)

    # Also check directly in bundle dir (flat layout)
    bundled_flat = bundle_dir / "ffmpeg.exe"
    if bundled_flat.exists():
        return str(bundled_flat)

    # 2. Check system PATH
    found = shutil.which("ffmpeg")
    if found:
        return found

    # 3. Common Windows install locations
    common_paths = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links" / "ffmpeg.exe",
        Path("C:/ffmpeg/bin/ffmpeg.exe"),
        Path("C:/Program Files/ffmpeg/bin/ffmpeg.exe"),
        Path("C:/Program Files (x86)/ffmpeg/bin/ffmpeg.exe"),
        Path.home() / "ffmpeg" / "bin" / "ffmpeg.exe",
        Path.home() / "scoop" / "shims" / "ffmpeg.exe",
    ]

    for p in common_paths:
        if p.exists():
            return str(p)

    return ""


class ScreenRecorder:
    """Manages screen capture and FFmpeg encoding pipeline."""

    def __init__(self, output_dir: str | None = None, fps: int = 30):
        self.fps = fps
        self.output_dir = Path(output_dir) if output_dir else Path.home() / "Videos" / "ScreenRecorder"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self._ffmpeg_process: subprocess.Popen | None = None
        self._capture_thread: threading.Thread | None = None
        self._recording = False
        self._paused = False
        self._lock = threading.Lock()
        self._current_file: Path | None = None

    @property
    def is_recording(self) -> bool:
        return self._recording

    @property
    def is_paused(self) -> bool:
        return self._paused

    @property
    def current_file(self) -> Path | None:
        return self._current_file

    def start(self) -> Path:
        """Start a new recording. Returns the output file path."""
        if self._recording:
            raise RuntimeError("Already recording")

        # Verify FFmpeg is available
        ffmpeg_path = _find_ffmpeg()
        if not ffmpeg_path:
            raise FileNotFoundError(
                "FFmpeg not found. Install it with: winget install FFmpeg\n"
                "Then restart this app."
            )

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self._current_file = self.output_dir / f"recording_{timestamp}.mp4"

        # Detect primary monitor resolution
        with mss.mss() as sct:
            monitor = sct.monitors[1]  # Primary monitor
            self._width = monitor["width"]
            self._height = monitor["height"]

        # Ensure even dimensions (H.264 requirement)
        width = self._width if self._width % 2 == 0 else self._width - 1
        height = self._height if self._height % 2 == 0 else self._height - 1

        # Launch FFmpeg subprocess
        cmd = [
            ffmpeg_path,
            "-y",  # Overwrite output
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "bgra",  # mss captures in BGRA
            "-s", f"{width}x{height}",
            "-r", str(self.fps),
            "-i", "-",  # Read from stdin
            "-an",  # No audio
            "-vcodec", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "ultrafast",
            "-crf", "23",
            str(self._current_file),
        ]

        self._ffmpeg_process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )

        self._recording = True
        self._paused = False

        # Start capture thread
        self._capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._capture_thread.start()

        return self._current_file

    def pause(self):
        """Toggle pause state."""
        if not self._recording:
            return
        with self._lock:
            self._paused = not self._paused

    def stop(self) -> Path | None:
        """Stop recording and finalize the MP4 file."""
        if not self._recording:
            return None

        self._recording = False
        self._paused = False

        # Wait for capture thread to finish
        if self._capture_thread and self._capture_thread.is_alive():
            self._capture_thread.join(timeout=5)

        # Close FFmpeg stdin to signal end of stream
        if self._ffmpeg_process and self._ffmpeg_process.stdin:
            try:
                self._ffmpeg_process.stdin.close()
            except OSError:
                pass
            self._ffmpeg_process.wait(timeout=10)

        self._ffmpeg_process = None
        return self._current_file

    def _capture_loop(self):
        """Capture frames and pipe to FFmpeg. Runs on a background thread."""
        frame_interval = 1.0 / self.fps

        with mss.mss() as sct:
            monitor = sct.monitors[1]

            while self._recording:
                loop_start = time.perf_counter()

                with self._lock:
                    if self._paused:
                        time.sleep(0.05)
                        continue

                # Grab frame
                frame = sct.grab(monitor)
                # Convert to raw bytes (BGRA)
                raw = frame.rgb  # Actually BGRA from mss on Windows
                # mss .rgb gives BGR, we need to use the raw attribute
                raw_bytes = bytes(frame.raw)

                # Crop to even dimensions if needed
                if self._width % 2 != 0 or self._height % 2 != 0:
                    img = Image.frombytes("RGBA", (frame.width, frame.height), raw_bytes, "raw", "BGRA")
                    width = self._width if self._width % 2 == 0 else self._width - 1
                    height = self._height if self._height % 2 == 0 else self._height - 1
                    img = img.crop((0, 0, width, height))
                    raw_bytes = img.tobytes("raw", "BGRA")

                # Write to FFmpeg
                try:
                    if self._ffmpeg_process and self._ffmpeg_process.stdin:
                        self._ffmpeg_process.stdin.write(raw_bytes)
                except (OSError, BrokenPipeError):
                    break

                # Maintain target FPS
                elapsed = time.perf_counter() - loop_start
                sleep_time = frame_interval - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)
