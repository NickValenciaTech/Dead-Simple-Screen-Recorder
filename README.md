# Screen Recorder

A dead-simple, free screen recorder for Windows. Three buttons: Start, Pause, Stop. Records your screen to MP4. No audio. No account. No cloud. No BS.

![Windows](https://img.shields.io/badge/platform-Windows%2010%2F11-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Price](https://img.shields.io/badge/price-free-brightgreen)

## Download

**[Download the latest release →](../../releases/latest)**

> Windows may show a SmartScreen prompt on first run. Click "More info" → "Run anyway" to proceed. This app has zero network activity and collects no data.

## Features

- **Three buttons** — Start (●), Pause (❚❚), Stop (■). Nothing else to learn.
- **Floating toolbar** — tiny, always-on-top, draggable. Stays out of your way.
- **System tray** — right-click for controls, double-click to show toolbar.
- **H.264 MP4 output** — plays everywhere, small file size.
- **No account, no internet, no subscription** — runs 100% offline.
- **No audio** — screen capture only, by design.

## Output

Recordings save to `~/Videos/ScreenRecorder/`

Filename format: `recording_YYYY-MM-DD_HH-MM-SS.mp4`

## Build from Source

Requires Python 3.11+ and FFmpeg on PATH.

```bash
pip install -r requirements.txt
python run.py
```

### Build the .exe

```bash
# Place ffmpeg.exe in ffmpeg/ folder first
pip install pyinstaller
pyinstaller build.spec
```

Output: `dist/ScreenRecorder.exe`

## Architecture

- **Capture:** mss (30fps, primary monitor)
- **Encoding:** FFmpeg subprocess (H.264, ultrafast, CRF 23)
- **UI:** PyQt6 frameless widget + system tray
- **Packaging:** PyInstaller single-file .exe with bundled FFmpeg

## License

MIT — do whatever you want with it.

---

*A Nick Valencia product.*
