# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec: single-file GUI executable (Windows, Linux, macOS)."""
import sys
from pathlib import Path

interface_dir = Path(SPECPATH)
repo_root = interface_dir.parent

datas = [
    (str(repo_root / "abondances"), "abondances"),
]
spectrum_file = repo_root / "spectrum_list.txt"
if spectrum_file.is_file():
    datas.append((str(spectrum_file), "."))

block_cipher = None

a = Analysis(
    [str(interface_dir / "interface.py")],
    pathex=[str(interface_dir)],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "matplotlib.backends.backend_tkagg",
        "PIL._tkinter_finder",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "matplotlib.tests",
        "numpy.tests",
        "openpyxl.tests",
        "pytest",
    ],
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
    name="interface",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=sys.platform == "darwin",
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)