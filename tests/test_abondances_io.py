"""Tests for abundances file load and save."""
from copy import deepcopy
from pathlib import Path

import Main
from abondances_io import apply_element_edits, calc_dict_from_catalog, load_catalog, save_catalog


def _catalog_path() -> Path:
    return Path(__file__).resolve().parents[1] / "abondances" / "abondances.txt"


def test_load_catalog_includes_last_element():
    catalog = load_catalog(_catalog_path())
    symbols = {record.symbol for record in catalog if not record.is_placeholder}
    assert "U" in symbols
    uranium = [
        record
        for record in catalog
        if record.symbol == "U" and not record.is_placeholder
    ]
    assert len(uranium) == 3


def test_calc_dict_matches_upload_abundances():
    path = str(_catalog_path())
    catalog = load_catalog(path)
    from_calc = calc_dict_from_catalog(catalog)
    from_upload = Main.upload_abundances(path)
    assert set(from_calc) == set(from_upload)
    for symbol in from_calc:
        assert len(from_calc[symbol]) == len(from_upload[symbol])


def test_save_catalog_updates_abundance_and_round_trips(tmp_path):
    source = _catalog_path()
    catalog = load_catalog(source)
    content = calc_dict_from_catalog(catalog)
    oxygen = Main.relative_to_total(deepcopy(content["O"]))
    oxygen[0][1] = 90.0
    oxygen[1][1] = 5.0
    oxygen[2][1] = 5.0
    content["O"] = Main.total_to_relative(oxygen)

    target = tmp_path / "abondances_out.txt"
    save_catalog(catalog, content, target)

    reloaded = Main.upload_abundances(str(target))
    assert len(reloaded["O"]) == 3
    reloaded_percent = Main.relative_to_total(deepcopy(reloaded["O"]))
    assert abs(reloaded_percent[0][1] - 90.0) < 0.2


def test_apply_element_edits_rejects_bad_sum():
    path = str(_catalog_path())
    content = Main.upload_abundances(path)
    try:
        apply_element_edits(content, "O", [99.0, 0.5], [16.0, 17.0])
        raised = False
    except ValueError:
        raised = True
    assert raised