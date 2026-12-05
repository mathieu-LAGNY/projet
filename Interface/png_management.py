#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export spectrum bar charts to PNG."""
import matplotlib.pyplot as plt


def export_diag(result, name, raw_formula):
    """Save a direct-calculation bar chart for the given formula."""
    _fig, ax = plt.subplots()

    ax.set_title("Direct calculation for " + raw_formula)

    x_values = [row[0] for row in result]
    heights = [row[1] for row in result]
    bar_width = 0.02

    columns = plt.bar(x_values, heights, bar_width, color="blue")

    plt.xlim(min(x_values) - 1, max(x_values) + 1)
    plt.ylim(0, 110)

    def autolabel(bars):
        for bar in bars:
            label = str(round(bar.get_x(), 2)) + " ; " + str(round(bar.get_height(), 0))
            if round(bar.get_height(), 0) == 0:
                label = round(bar.get_x(), 2)
            ax.annotate(
                "{}".format(label),
                xy=(bar.get_x(), bar.get_height()),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
            )

    autolabel(columns)

    try:
        plt.savefig("../" + name)
    except OSError:
        plt.savefig(name)