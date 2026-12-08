"""Tests for release zip helper script."""
from __future__ import annotations

import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_package_release_zip_script(tmp_path: Path):
    exe = tmp_path / "interface.exe"
    exe.write_bytes(b"fake")
    out = tmp_path / "out.zip"
    subprocess.check_call(
        [
            sys.executable,
            str(ROOT / "scripts" / "package_release_zip.py"),
            "--version",
            "0.1.0",
            "--platform",
            "linux-x64",
            "--executable",
            str(exe),
            "--out",
            str(out),
            "--source-url",
            "https://example.com/tag/v0.1.0",
        ],
        cwd=ROOT,
    )
    with zipfile.ZipFile(out) as zf:
        names = set(zf.namelist())
        readme = zf.read("README.txt").decode("utf-8")
    assert names == {"interface.exe", "README.txt"}
    assert "0.1.0" in readme
    assert "Linux x64" in readme
    assert "https://example.com/tag/v0.1.0" in readme