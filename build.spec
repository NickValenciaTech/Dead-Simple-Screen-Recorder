# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for Screen Recorder
# Build with: pyinstaller build.spec
#
# BEFORE BUILDING:
# Place ffmpeg.exe in a folder called "ffmpeg/" at the project root.
# Download a static build from: https://www.gyan.dev/ffmpeg/builds/
# (get ffmpeg-release-essentials.zip, extract just ffmpeg.exe)

block_cipher = None

a = Analysis(
    ['run.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Bundle ffmpeg.exe with the app
        ('ffmpeg/ffmpeg.exe', 'ffmpeg'),
        # Bundle icon for tray
        ('assets/icon.png', 'assets'),
    ],
    hiddenimports=['mss', 'mss.windows'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ScreenRecorder',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',  # App icon for exe and taskbar
)
