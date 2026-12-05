"""Smoke tests for direct and inverse spectrum calculations."""
import Main
from calcul_direct import calculdirect
from calcul_inverse import problemeinverse
from paths import abundances_file


def _water_molecule():
    abundances = Main.upload_abundances(str(abundances_file()))
    return Main.read_formula("H2O", abundances)


def test_calculdirect_water_returns_normalized_peaks():
    molecule = _water_molecule()
    result = calculdirect(molecule, resolution=0.1, sensibilite=0.00001)
    assert len(result) >= 1
    assert max(peak[1] for peak in result) == 100.0


def test_problemeinverse_water_runs_without_error():
    molecule = _water_molecule()
    resolution = 0.1
    sensibilite = 0.00001
    theoretical = calculdirect(molecule, resolution, sensibilite)
    measured = [[peak[0], peak[1], 1] for peak in theoretical]
    sortie, _errors = problemeinverse(
        molecule, [1], measured, resolution, sensibilite
    )
    assert len(sortie) >= 1