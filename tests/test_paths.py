import sys
from pathlib import Path

from paths import (
    REPO_ROOT,
    abundances_file,
    application_root,
    default_spectrum_file,
    ensure_writable_bundled_data,
)


def test_repo_root_contains_interface_and_abondances():
    assert (REPO_ROOT / "Interface").is_dir()
    assert (REPO_ROOT / "abondances").is_dir()


def test_default_paths_under_repo_root():
    assert abundances_file().parent == REPO_ROOT / "abondances"
    assert default_spectrum_file().parent == REPO_ROOT


def test_application_root_when_frozen(tmp_path, monkeypatch):
    fake_exe = tmp_path / "interface.exe"
    fake_exe.touch()
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(fake_exe))
    assert application_root() == tmp_path.resolve()


def test_ensure_writable_bundled_data_copies_from_meipass(tmp_path, monkeypatch):
    exe_dir = tmp_path / "install"
    exe_dir.mkdir()
    fake_exe = exe_dir / "interface.exe"
    fake_exe.touch()

    bundle = tmp_path / "_bundle"
    bundle.mkdir()
    (bundle / "abondances").mkdir()
    (bundle / "abondances" / "abondances.txt").write_text("test data", encoding="utf-8")
    (bundle / "spectrum_list.txt").write_text("1 1", encoding="utf-8")

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(fake_exe))
    monkeypatch.setattr(sys, "_MEIPASS", str(bundle), raising=False)

    ensure_writable_bundled_data()

    assert (exe_dir / "abondances" / "abondances.txt").read_text(encoding="utf-8") == "test data"
    assert (exe_dir / "spectrum_list.txt").is_file()