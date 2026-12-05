"""Load and save the isotopic abundances text catalog."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class IsotopeRecord:
    atomic_number: str
    isotope_name: str | None
    mass_text: str | None
    abundance_text: str | None
    symbol: str
    mass_value: float | None = None
    abundance_value: float | None = None
    is_placeholder: bool = False


def _enlever_incertitudes(chaine: str) -> float:
    for index, caractere in enumerate(chaine):
        if caractere == "(":
            return float(chaine[:index])
    return float(chaine)


def _symbol_from_isotope_name(name: str) -> str:
    for index, char in enumerate(name):
        if char.isalpha():
            return name[index:]
    return name


def load_catalog(filename: str | Path) -> list[IsotopeRecord]:
    records: list[IsotopeRecord] = []
    current_symbol = ""

    with open(filename, encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.rstrip("\n")
            if not line.strip():
                continue
            parts = [token for token in line.split(" ") if token != ""]

            if len(parts) == 2:
                current_symbol = parts[1]
                records.append(
                    IsotopeRecord(
                        atomic_number=parts[0],
                        isotope_name=None,
                        mass_text=None,
                        abundance_text=None,
                        symbol=current_symbol,
                        is_placeholder=True,
                    )
                )
                continue

            if len(parts) == 4:
                current_symbol = _symbol_from_isotope_name(parts[1])
                mass_value = _enlever_incertitudes(parts[2])
                abundance_value = _enlever_incertitudes(parts[3])
                records.append(
                    IsotopeRecord(
                        atomic_number=parts[0],
                        isotope_name=parts[1],
                        mass_text=parts[2],
                        abundance_text=parts[3],
                        symbol=current_symbol,
                        mass_value=mass_value,
                        abundance_value=abundance_value,
                    )
                )
                continue

            if len(parts) == 3:
                mass_value = _enlever_incertitudes(parts[1])
                abundance_value = _enlever_incertitudes(parts[2])
                records.append(
                    IsotopeRecord(
                        atomic_number="",
                        isotope_name=parts[0],
                        mass_text=parts[1],
                        abundance_text=parts[2],
                        symbol=current_symbol,
                        mass_value=mass_value,
                        abundance_value=abundance_value,
                    )
                )
                continue

            raise ValueError(f"Unexpected abundances line: {line!r}")

    return records


def calc_dict_from_catalog(catalog: list[IsotopeRecord]) -> dict[str, list[list[float]]]:
    """Build the calculation dictionary (dominant isotope scaled to 100)."""
    abundances: dict[str, list[list[float]]] = {}
    for record in catalog:
        if record.is_placeholder:
            if record.symbol not in abundances:
                abundances[record.symbol] = []
            continue
        abundances.setdefault(record.symbol, []).append(
            [record.mass_value, record.abundance_value]
        )

    for symbol, isotopes in abundances.items():
        if not isotopes:
            continue
        dominant = max(isotope[1] for isotope in isotopes)
        for isotope in isotopes:
            isotope[1] = 100.0 * isotope[1] / dominant

    return abundances


def _match_mass(left: float, right: float, tolerance: float = 1e-4) -> bool:
    return abs(left - right) <= tolerance


def _format_abundance(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text or "0"


def _file_percents_for_symbol(
    content_calc: dict[str, list[list[float]]], symbol: str
) -> dict[float, float]:
    from copy import deepcopy

    import Main

    isotopes = content_calc.get(symbol, [])
    if not isotopes:
        return {}
    normalized = Main.relatif_to_total(deepcopy(isotopes))
    return {pair[0]: pair[1] for pair in normalized}


def save_catalog(
    catalog: list[IsotopeRecord],
    content_calc: dict[str, list[list[float]]],
    filename: str | Path,
) -> None:
    """Write catalog lines, updating abundances from the in-memory calculation dict."""
    percents_by_symbol = {
        symbol: _file_percents_for_symbol(content_calc, symbol)
        for symbol in content_calc
    }

    lines: list[str] = []
    for record in catalog:
        if record.is_placeholder:
            lines.append(f"{record.atomic_number}  {record.symbol}")
            continue

        symbol_percents = percents_by_symbol.get(record.symbol, {})
        abundance_value = record.abundance_value
        for mass, percent in symbol_percents.items():
            if _match_mass(record.mass_value, mass):
                abundance_value = percent
                break

        abundance_text = _format_abundance(abundance_value)
        if record.atomic_number:
            lines.append(
                f"{record.atomic_number:<3} {record.isotope_name:<7} "
                f"{record.mass_text:<20} {abundance_text}"
            )
        else:
            lines.append(
                f"    {record.isotope_name:<7} {record.mass_text:<20} {abundance_text}"
            )

    path = Path(filename)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def apply_element_edits(
    content_calc: dict[str, list[list[float]]],
    symbol: str,
    percent_values: list[float],
    isotope_masses: list[float],
) -> None:
    """Validate user percents (sum 100) and store calc-format isotope abundances."""
    if len(percent_values) != len(isotope_masses):
        raise ValueError("Isotope count does not match the element editor.")

    total = sum(percent_values)
    if total < 99.9 or total > 100.1:
        raise ValueError("The sum of isotopic abundances must be equal to 100.")

    pairs = [
        [isotope_masses[index], percent_values[index]]
        for index in range(len(isotope_masses))
    ]
    import Main

    content_calc[symbol] = Main.total_to_relatif(pairs)