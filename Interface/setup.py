#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cx_Freeze packaging for the mass spectrometer GUI."""
from pathlib import Path

from cx_Freeze import Executable, setup

REPO_ROOT = Path(__file__).resolve().parent.parent
ABONDANCES_DIR = REPO_ROOT / "abondances"

setup(
    name="mass-spectrometer",
    version="0.5",
    description="Isotopic mass spectrum calculator",
    executables=[Executable("interface.py")],
    options={
        "build_exe": {
            "include_files": [
                (str(ABONDANCES_DIR), "abondances"),
            ],
        },
    },
)