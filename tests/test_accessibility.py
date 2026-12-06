"""Unit tests for accessibility helpers (no GUI event loop)."""
from ui_accessibility import (
    collect_periodic_symbols,
    describe_field,
    high_contrast_enabled,
    mnemonic_index,
)


def test_collect_periodic_symbols_skips_placeholders():
    symbols = collect_periodic_symbols()
    assert "H" in symbols
    assert "U" in symbols
    assert "57-71" not in symbols
    assert symbols == sorted(symbols, key=lambda item: (len(item), item))


def test_describe_field_joins_hint():
    assert describe_field("Formula", "Example H2O") == "Formula. Example H2O"
    assert describe_field("Formula") == "Formula"


def test_mnemonic_index_finds_letter():
    assert mnemonic_index("About", "b") == 1
    assert mnemonic_index("File", "f") == 0
    assert mnemonic_index("Excel (.xlsx)…", "e") == 0


def test_high_contrast_env(monkeypatch):
    monkeypatch.delenv("MASS_SPEC_A11Y_HIGH_CONTRAST", raising=False)
    assert high_contrast_enabled() is False
    monkeypatch.setenv("MASS_SPEC_A11Y_HIGH_CONTRAST", "1")
    assert high_contrast_enabled() is True