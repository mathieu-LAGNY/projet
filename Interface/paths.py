"""Resolve project data paths for development and frozen (PyInstaller) runs."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

INTERFACE_DIR = Path(__file__).resolve().parent


def is_frozen() -> bool:
    """True when the app runs from a frozen PyInstaller bundle."""
    return bool(getattr(sys, "frozen", False))


def is_onefile_bundle() -> bool:
    """True when read-only assets are unpacked under sys._MEIPASS (PyInstaller --onefile)."""
    return is_frozen() and bool(getattr(sys, "_MEIPASS", None))


def application_root(module_file: Path | None = None) -> Path:
    """
    Writable data root: default abundances and spectrum path.

    Development: repository root (parent of Interface/).
    Frozen: folder that contains the main executable.
    """
    if is_frozen():
        return Path(sys.executable).resolve().parent
    root_file = module_file if module_file is not None else Path(__file__)
    return root_file.resolve().parent.parent


def bundle_resource_root() -> Path | None:
    """Directory where the packager placed read-only copies of data files."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass)
    if is_frozen():
        return application_root()
    return None


def ensure_writable_bundled_data() -> None:
    """
    Copy default data beside the executable for PyInstaller one-file builds.

    The one-file exe unpacks to a temp folder. User edits must live next to the exe.
    """
    if not is_onefile_bundle():
        return
    source_root = Path(sys._MEIPASS)
    target_root = application_root()

    source_abondances = source_root / "abondances"
    target_abondances = target_root / "abondances"
    if source_abondances.is_dir() and not target_abondances.is_dir():
        shutil.copytree(source_abondances, target_abondances)

    for filename in ("spectrum_list.txt",):
        source_file = source_root / filename
        target_file = target_root / filename
        if source_file.is_file() and not target_file.is_file():
            shutil.copy2(source_file, target_file)


REPO_ROOT = application_root()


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