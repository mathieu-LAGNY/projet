#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export spectrum bar charts to PNG."""
from pathlib import Path

import matplotlib.pyplot as plt


def draw_direct_spectrum_on_axes(ax, result, raw_formula):
    """Draw a direct-calculation bar chart on the given matplotlib axes."""
    ax.set_title("Direct calculation for " + raw_formula)
    x_values = [row[0] for row in result]
    heights = [row[1] for row in result]
    columns = ax.bar(x_values, heights, 0.02, color="blue")
    ax.set_xlim(min(x_values) - 1, max(x_values) + 1)
    ax.set_ylim(0, 110)

    for column in columns:
        label = str(round(column.get_x(), 2)) + " ; " + str(
            round(column.get_height(), 0)
        )
        if round(column.get_height(), 0) == 0:
            label = round(column.get_x(), 2)
        ax.annotate(
            "{}".format(label),
            xy=(column.get_x(), column.get_height()),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
        )


def create_direct_spectrum_figure(result, raw_formula):
    """Return a new figure with the direct-calculation bar chart."""
    figure, axis = plt.subplots()
    draw_direct_spectrum_on_axes(axis, result, raw_formula)
    return figure


def export_diag(result, filename, raw_formula):
    """Save a direct-calculation bar chart to a PNG file."""
    path = Path(filename)
    if path.suffix.lower() != ".png":
        path = path.with_suffix(".png")
    figure = create_direct_spectrum_figure(result, raw_formula)
    try:
        figure.savefig(path)
    finally:
        plt.close(figure)