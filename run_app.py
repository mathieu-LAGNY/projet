#!/usr/bin/env python3
"""Launch the mass spectrometer GUI from the repository root."""
import runpy
import sys
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent
    interface_dir = root / "Interface"
    sys.path.insert(0, str(interface_dir))
    from app_logging import configure_logging

    configure_logging()
    runpy.run_path(str(interface_dir / "interface.py"), run_name="__main__")


if __name__ == "__main__":
    main()