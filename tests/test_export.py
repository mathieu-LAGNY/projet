"""Tests for spectrum export helpers."""
from pathlib import Path

import png_management
from xls_management import export_xls


def test_export_xls_writes_xlsx(tmp_path):
    result = [[18.0, 100.0], [19.0, 5.0]]
    target = tmp_path / "out"
    export_xls(result, str(target))
    path = tmp_path / "out.xlsx"
    assert path.is_file()


def test_export_xls_keeps_existing_extension(tmp_path):
    result = [[1.0, 100.0]]
    target = tmp_path / "data.xlsx"
    export_xls(result, str(target))
    assert target.is_file()


def test_create_direct_spectrum_figure_returns_figure():
    result = [[10.0, 100.0], [11.0, 10.0]]
    figure = png_management.create_direct_spectrum_figure(result, "H2O")
    assert figure.axes
    import matplotlib.pyplot as plt

    plt.close(figure)