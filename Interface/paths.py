"""Resolve project data paths relative to the repository root."""
from pathlib import Path

INTERFACE_DIR = Path(__file__).resolve().parent
REPO_ROOT = INTERFACE_DIR.parent


def abundances_file() -> Path:
    return REPO_ROOT / "abondances" / "abondances.txt"


def abundances_dir() -> Path:
    return REPO_ROOT / "abondances"


def default_spectrum_file() -> Path:
    return REPO_ROOT / "spectrum_list.txt"


def repo_root() -> Path:
    return REPO_ROOT


def spectrum_fixture_file() -> Path:
    return REPO_ROOT / "tests" / "fixtures" / "spectrum_sample.txt"