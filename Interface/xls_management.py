#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export calculation results to Excel."""
from openpyxl import Workbook


def export_xls(result, name):
    """Write mass and relative intensity columns to an .xlsx file."""
    workbook = Workbook()
    worksheet = workbook.active

    worksheet["A1"] = "Mass"
    worksheet["B1"] = "Relative intensity"

    for i in range(len(result)):
        worksheet["A" + str(i + 2)] = result[i][0]
        worksheet["B" + str(i + 2)] = result[i][1]

    try:
        workbook.save("../" + name + ".xlsx")
    except OSError:
        workbook.save(name + ".xlsx")