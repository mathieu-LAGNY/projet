#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Isotopic abundances, formula parsing, and measured spectrum loading."""
from copy import deepcopy

from paths import abundances_file, default_spectrum_file

from abondances_io import (
    apply_element_edits,
    calc_dict_from_catalog,
    load_catalog,
    save_catalog,
)


def strip_uncertainty(text: str) -> float:
    """Parse a numeric string and drop trailing uncertainty in parentheses."""
    for index, char in enumerate(text):
        if char == "(":
            return float(text[:index])
    return float(text)


# Backward-compatible alias used by older code paths.
enlever_incertitudes = strip_uncertainty


def is_number(value) -> bool:
    """Return True if value can be parsed as an integer."""
    try:
        int(value)
        return True
    except (TypeError, ValueError):
        return False


def upload_abundances(filename=None):
    """Load isotopic abundances and normalize each element (dominant isotope = 100)."""
    if filename is None:
        filename = str(abundances_file())
    return calc_dict_from_catalog(load_catalog(filename))


# Deprecated French name.
upload_abondances = upload_abundances


def load_abundances_bundle(filename=None):
    """Return (file catalog, calculation dictionary) for the abundances file."""
    if filename is None:
        filename = str(abundances_file())
    catalog = load_catalog(filename)
    return catalog, calc_dict_from_catalog(catalog)


def save_abundances_bundle(catalog, content, filename):
    """Write abundances to disk using the on-disk catalog layout."""
    save_catalog(catalog, content, filename)


save_abondances_bundle = save_abundances_bundle


def read_formula(formula, abundances=None):
    """Parse a molecular formula into [[isotope_table], atom_count], ..."""
    if abundances is None:
        abundances = upload_abundances()
    if formula == "":
        return None
    chars = list(formula)
    index = 0
    molecule = []
    while index != len(chars):
        if formula[index].isupper():
            next_index = index + 1
            if index + 1 == len(formula) or formula[index + 1].isupper():
                molecule.append([abundances[formula[index]], 1])
                index += 1
            elif is_number(formula[index + 1]):
                count_text = ""
                while is_number(formula[next_index]):
                    count_text += formula[next_index]
                    next_index += 1
                    if next_index >= len(formula):
                        break
                molecule.append([abundances[formula[index]], int(count_text)])

            elif formula[index + 1].islower():
                next_index += 1
                symbol = formula[index] + formula[index + 1]
                if formula[index + 2].isupper():
                    molecule.append([abundances[symbol], 1])
                elif is_number(formula[index + 2]):
                    count_text = ""
                    while is_number(formula[next_index]):
                        count_text += formula[next_index]
                        next_index += 1
                        if next_index >= len(formula):
                            break
                    molecule.append([abundances[symbol], int(count_text)])
        index = next_index
    return molecule


def insertion_sort(result, sort_column_index):
    """Sort peaks in descending order on column sort_column_index."""
    sorted_result = deepcopy(result)
    length = len(result)

    for i in range(1, length):
        current = sorted_result[i]
        j = i
        while (j > 0) and sorted_result[j - 1][sort_column_index] > current[sort_column_index]:
            sorted_result[j] = sorted_result[j - 1]
            j = j - 1
        sorted_result[j] = current

    return sorted_result


# Backward-compatible alias.
tri_insert = insertion_sort


def relative_to_total(result):
    """Scale abundances so they sum to 100."""
    total = 0.0
    for row in result:
        total += row[1]
    for row in result:
        row[1] = 100 * row[1] / total
    return result


def total_to_relative(result):
    """Scale abundances so the largest value is 100."""
    maximum = 0.0
    for row in result:
        if row[1] > maximum:
            maximum = row[1]
    for row in result:
        row[1] = 100 * row[1] / maximum
    return result


def convert_scientific_notation(text: str) -> float:
    """Parse floats such as 2.911e3."""
    for index, char in enumerate(text):
        if char == "e":
            return float(text[:index]) * (10 ** float(text[index + 1]))
    return float(text)


# Backward-compatible alias.
convert_power = convert_scientific_notation


def upload_spectrum(filename=None):
    """Load the zoomed region from an exported spectrum text file."""
    if filename is None:
        filename = str(default_spectrum_file())
    try:
        with open(filename, encoding="utf-16") as handle:
            raw_text = handle.read()
    except OSError:
        with open(filename, "r", encoding="utf-8") as handle:
            raw_text = handle.read()

    rows = raw_text.split("\n")[3:]

    for i, line in enumerate(rows):
        cells = [cell for cell in line.split("\t") if cell != ""]
        rows[i] = [convert_scientific_notation(cell) for cell in cells]

    index = 0
    while index < len(rows):
        if len(rows[index]) == 4:
            rows[index] = rows[index][2:]
            index += 1
        else:
            del rows[index]
    return rows