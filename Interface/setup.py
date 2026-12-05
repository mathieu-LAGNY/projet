#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cx_Freeze packaging for the mass spectrometer GUI."""
from cx_Freeze import Executable, setup

setup(
    name="mass-spectrometer",
    version="0.5",
    description="Isotopic mass spectrum calculator",
    executables=[Executable("interface.py")],
)