# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for GrabYT
Build command: pyinstaller grabyt.spec
"""

import sys
from pathlib import Path

block_cipher = None

# Application info
APP_NAME = 'GrabYT'
APP_VERSION = '1.0.0'

# Paths
ROOT_DIR = Path(SPECPATH)
SRC_DIR = ROOT_DIR / 'src'
ICON_FILE = ROOT_DIR / 'Icon.ico'

a = Analysis(
    ['main.py'],
    pathex=[str(ROOT_DIR)],
    binaries=[],
    datas=[
        # Include src package
        (str(SRC_DIR), 'src'),
        # Include icon files
        (str(ROOT_DIR / 'Icon.ico'), '.'),
        (str(ROOT_DIR / 'Icon.png'), '.'),
    ],
    hiddenimports=[
        'customtkinter',
        'PIL',
        'PIL._tkinter_finder',
        'yt_dlp',
        'requests',
        'darkdetect',
        'tkinter',
        'tkinter.filedialog',
    ],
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
    name=APP_NAME,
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
    icon=str(ICON_FILE) if ICON_FILE.exists() else None,
    version=None,
)
