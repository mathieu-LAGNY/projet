"""Tests for abundance parsing and formula reading."""
from pathlib import Path

import Main
from paths import abundances_file, default_spectrum_file, spectrum_fixture_file


def test_abundances_file_exists():
    assert abundances_file().is_file()


def test_strip_uncertainty_removes_parentheses():
    assert Main.strip_uncertainty("35.967545106(29)") == 35.967545106


def test_convert_scientific_notation():
    assert Main.convert_scientific_notation("2.911e3") == 2911.0


def test_upload_abundances_normalizes_to_100_for_dominant_isotope():
    data = Main.upload_abundances(str(abundances_file()))
    oxygen = data["O"]
    assert max(iso[1] for iso in oxygen) == 100.0


def test_read_formula_water():
    data = Main.upload_abundances(str(abundances_file()))
    molecule = Main.read_formula("H2O", data)
    assert len(molecule) == 2
    assert molecule[0][1] == 2
    assert molecule[1][1] == 1


def test_parse_oxygen_spec_accepts_comma_list():
    assert Main.parse_oxygen_spec("1,1,3") == [1, 1, 3]


def test_parse_oxygen_spec_rejects_float_counts():
    try:
        Main.parse_oxygen_spec("1.5")
        raised = False
    except ValueError:
        raised = True
    assert raised


def test_read_formula_unknown_element():
    data = Main.upload_abundances(str(abundances_file()))
    try:
        Main.read_formula("Xy", data)
        raised = False
    except ValueError:
        raised = True
    assert raised


def test_upload_spectrum_returns_mass_intensity_pairs():
    rows = Main.upload_spectrum(str(spectrum_fixture_file()))
    assert len(rows) > 0
    assert len(rows[0]) == 2


def test_upload_spectrum_large_file_optional():
    spectrum_path = default_spectrum_file()
    if not spectrum_path.is_file():
        return
    rows = Main.upload_spectrum(str(spectrum_path))
    assert len(rows) > 0