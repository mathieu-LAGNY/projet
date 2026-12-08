#!/usr/bin/env python3
"""Build a single-file desktop bundle (PyInstaller) for the current OS."""
import subprocess
import sys
from pathlib import Path


def frozen_executable_path(interface_dir: Path | None = None) -> Path:
    """Path to the one-file PyInstaller output for this platform."""
    base = interface_dir or Path(__file__).resolve().parent
    name = "interface.exe" if sys.platform == "win32" else "interface"
    return base / "dist" / name


def main() -> None:
    interface_dir = Path(__file__).resolve().parent
    spec = interface_dir / "interface_onefile.spec"
    subprocess.check_call(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", str(spec)],
        cwd=interface_dir,
    )
    output = frozen_executable_path(interface_dir)
    if not output.is_file():
        raise SystemExit(f"Expected output not found: {output}")
    size_mb = output.stat().st_size / (1024 * 1024)
    print(f"Built: {output} ({size_mb:.1f} MiB)")


if __name__ == "__main__":
    main()