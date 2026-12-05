from pathlib import Path

from paths import REPO_ROOT, abondances_file, default_spectrum_file


def test_repo_root_contains_interface_and_abondances():
    assert (REPO_ROOT / "Interface").is_dir()
    assert (REPO_ROOT / "abondances").is_dir()


def test_default_paths_under_repo_root():
    assert abondances_file().parent == REPO_ROOT / "abondances"
    assert default_spectrum_file().parent == REPO_ROOT