"""Resolve project data paths relative to the repository root."""
from pathlib import Path

INTERFACE_DIR = Path(__file__).resolve().parent
REPO_ROOT = INTERFACE_DIR.parent


def abondances_file() -> Path:
    return REPO_ROOT / "abondances" / "abondances.txt"


def abondances_dir() -> Path:
    return REPO_ROOT / "abondances"


def default_spectrum_file() -> Path:
    return REPO_ROOT / "spectrum_list.txt"