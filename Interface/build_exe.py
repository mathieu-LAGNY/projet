#!/usr/bin/env python3
"""Build a single-file Windows executable (PyInstaller)."""
import subprocess
import sys
from pathlib import Path


def main() -> None:
    interface_dir = Path(__file__).resolve().parent
    spec = interface_dir / "interface_onefile.spec"
    subprocess.check_call(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", str(spec)],
        cwd=interface_dir,
    )
    output = interface_dir / "dist" / "interface.exe"
    if not output.is_file():
        raise SystemExit(f"Expected output not found: {output}")
    size_mb = output.stat().st_size / (1024 * 1024)
    print(f"Built: {output} ({size_mb:.1f} MiB)")


if __name__ == "__main__":
    main()