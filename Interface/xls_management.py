#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export calculation results to Excel."""
from pathlib import Path

from openpyxl import Workbook


def export_xls(result, filename):
    """Write mass and relative intensity columns to an .xlsx file."""
    path = Path(filename)
    if path.suffix.lower() not in (".xlsx", ".xls"):
        path = path.with_suffix(".xlsx")

    workbook = Workbook()
    worksheet = workbook.active

    worksheet["A1"] = "Mass"
    worksheet["B1"] = "Relative intensity"

    for i in range(len(result)):
        worksheet["A" + str(i + 2)] = result[i][0]
        worksheet["B" + str(i + 2)] = result[i][1]

    workbook.save(path)