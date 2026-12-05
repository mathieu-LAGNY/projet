#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tkinter GUI for direct and inverse mass spectrum calculations."""
import matplotlib.pyplot as plt
from functools import partial

import tkinter
from tkinter import CENTER, END, filedialog, messagebox, ttk

from matplotlib.backend_bases import key_press_handler
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

import Main
import png_management
import xls_management
from calcul_direct import calculdirect
from calcul_inverse import problemeinverse
from paths import abundances_dir, abundances_file


def show_isotope_information():
    """Open the periodic-table editor for natural isotopic abundances."""
    root = tkinter.Tk()
    root.title("Isotope Information")

    root.bind("<Escape>", lambda event: root.destroy())

    session = {"catalog": None, "content": None, "path": None}

    def render_periodic_table(filename=None):
        if filename is None:
            filename = str(abundances_file())
        catalog, content = Main.load_abundances_bundle(filename)
        session["catalog"] = catalog
        session["content"] = content
        session["path"] = filename

        def open_element_editor(abundances, symbol):
            isotopes = abundances[symbol]
            if not isotopes:
                messagebox.showinfo(
                    "No isotopes",
                    f"Element {symbol} has no natural isotope data in this file.",
                )
                return

            element_window = tkinter.Tk()
            element_window.title(symbol + " Information")

            def validate_element():
                try:
                    values = [float(entry.get()) for entry in entries]
                except ValueError:
                    messagebox.showinfo(
                        "Incorrect argument",
                        "Each isotopic abundance must be a number.",
                    )
                    return
                masses = [row[0] for row in percent_rows]
                try:
                    Main.apply_element_edits(abundances, symbol, values, masses)
                except ValueError as error:
                    messagebox.showinfo("Incorrect argument", str(error))
                    return
                element_window.destroy()

            element_window.bind("<Escape>", validate_element)

            percent_rows = Main.relative_to_total(isotopes)

            tkinter.Label(element_window, text="Isotope", padx=10, pady=10).grid(
                row=1, column=1
            )
            tkinter.Label(
                element_window, text="Isotopic abundance", padx=10, pady=10
            ).grid(row=1, column=2)

            entries = []
            for index in range(len(percent_rows)):
                tkinter.Label(
                    element_window,
                    text=symbol + str(round(percent_rows[index][0])),
                    padx=10,
                ).grid(row=index + 2, column=1)
                entry = tkinter.Entry(element_window)
                entry.grid(row=index + 2, column=2)
                entry.insert(0, str(percent_rows[index][1]))
                entries.append(entry)

            tkinter.Button(
                element_window,
                text="Validate",
                command=validate_element,
                padx=100,
            ).grid(row=len(percent_rows) + 3, columnspan=3)

        periodic_table = [
            ["H", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "He"],
            ["Li", "Be", "", "", "", "", "", "", "", "", "", "", "B", "C", "N", "O", "F", "Ne"],
            ["Na", "Mg", "", "", "", "", "", "", "", "", "", "", "Al", "Si", "P", "S", "Cl", "Ar"],
            ["K", "Ca", "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn", "Ga", "Ge", "As", "Se", "Br", "Kr"],
            ["Rb", "Sr", "Y", "Zr", "Nb", "Mo", "Tc", "Ru", "Rh", "Pd", "Ag", "Cd", "In", "Sn", "Sb", "Te", "I", "Xe"],
            ["Cs", "Ba", "57-71", "Hf", "Ta", "W", "Re", "Os", "Ir", "Pt", "Au", "Hg", "Tl", "Pb", "Bi", "Po", "At", "Rn"],
            ["Fr", "Ra", "89-103", "Rf", "Db", "Sg", "Bh", "Hs", "Mt", "Ds", "Rg", "Cn", "Uut", "Fl", "Uup", "Lv", "Ts", "Og"],
            ["", "", "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"],
            ["", "", "Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es", "Fm", "Md", "No", "Lr"],
        ]

        for row_index, row in enumerate(periodic_table):
            for column_index, symbol in enumerate(row):
                if symbol != "":
                    tkinter.Button(
                        root,
                        text=symbol,
                        command=partial(open_element_editor, session["content"], symbol),
                        width=2,
                        height=1,
                    ).grid(row=row_index, column=column_index)

    def upload_abundances_file():
        filename = filedialog.askopenfilename(
            initialdir=str(abundances_dir()),
            title="Select file",
            filetypes=[("txt files", ".txt"), ("all files", ".*")],
        )
        if filename:
            render_periodic_table(filename)

    def save_abundances_file(save_as=False):
        if session["content"] is None or session["catalog"] is None:
            messagebox.showinfo("Nothing to save", "Load an abundances file first.")
            return
        if save_as:
            filename = filedialog.asksaveasfilename(
                initialdir=str(abundances_dir()),
                title="Select file",
                filetypes=[("txt files", ".txt"), ("all files", ".*")],
            )
        else:
            filename = session["path"]
        if not filename:
            return
        try:
            Main.save_abundances_bundle(
                session["catalog"], session["content"], filename
            )
        except OSError as error:
            messagebox.showerror("Save failed", str(error))
            return
        session["path"] = filename
        messagebox.showinfo("Saved", f"Abundances saved to:\n{filename}")

    def save_abundances_as():
        save_abundances_file(save_as=True)

    menu_bar = tkinter.Menu(root)
    file_menu = tkinter.Menu(menu_bar, tearoff="0")
    menu_bar.add_cascade(label="File", menu=file_menu)
    file_menu.add_command(label="Upload", command=upload_abundances_file)
    file_menu.add_command(label="Save", command=save_abundances_file)
    file_menu.add_command(label="Save as", command=save_abundances_as)
    root.config(menu=menu_bar)

    render_periodic_table()
    tkinter.Button(
        root, text="Validate", command=save_abundances_file, padx=100
    ).grid(row=12, columnspan=20, pady=10)


def display_spectrum_chart(result, raw_formula):
    """Show an interactive bar chart for direct-calculation results."""
    window = tkinter.Tk()
    window.title("Results Chart")

    fig, ax = plt.subplots()
    ax.set_title("Direct calculation for " + raw_formula)

    x_values = [row[0] for row in result]
    heights = [row[1] for row in result]
    columns = plt.bar(x_values, heights, 0.02, color="blue")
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

    canvas = FigureCanvasTkAgg(fig, master=window)
    canvas.draw()
    toolbar = NavigationToolbar2Tk(canvas, window)
    toolbar.update()

    def on_key_press(event):
        key_press_handler(event, canvas, toolbar)

    canvas.mpl_connect("key_press_event", on_key_press)
    canvas.get_tk_widget().pack(side=tkinter.TOP, fill=tkinter.BOTH, expand=1)
    window.mainloop()


def execute_direct_calculation(
    parent, raw_formula, resolution, sensitivity, sort_index, result_widgets
):
    molecule = Main.read_formula(raw_formula)
    sensitivity = float(sensitivity)
    resolution = float(resolution)
    result = Main.insertion_sort(
        calculdirect(molecule, resolution, sensitivity), sort_index
    )

    for widget in result_widgets:
        widget.destroy()
    frame = tkinter.LabelFrame(
        parent, text="Results for " + raw_formula, padx=10, pady=10
    )
    frame.grid(row=5, column=1, columnspan=2, padx=10, pady=20)
    result_widgets.append(frame)

    for column_index, header in enumerate(
        ("Mass", "Relative intensity", "Number of peaks")
    ):
        label = tkinter.Label(frame, text=header, padx=10, pady=10)
        label.grid(row=1, column=column_index + 1)
        result_widgets.append(label)

    for row_index, row in enumerate(result):
        for column_index in range(3):
            label = tkinter.Label(frame, text=row[column_index], padx=10)
            label.grid(row=row_index + 2, column=column_index + 1)
            result_widgets.append(label)

    menu1.delete(1)
    item1.delete(0)
    item1.delete(0)
    menu1.add_command(
        label="See Spectrogram",
        command=lambda: display_spectrum_chart(result, raw_formula),
    )
    item1.add_command(
        label=".xls file", command=lambda: save_spectrum_xls(result)
    )
    item1.add_command(
        label=".png file",
        command=lambda: save_spectrum_png(result, raw_formula),
    )


def execute_inverse_calculation(
    parent,
    raw_formula,
    oxygen_spec,
    measured_spectrum,
    resolution,
    sensitivity,
    sort_index,
    result_widgets,
):
    molecule = Main.read_formula(raw_formula)
    sensitivity = float(sensitivity)
    resolution = float(resolution)
    result, _error_estimate = problemeinverse(
        molecule, oxygen_spec, measured_spectrum, resolution, sensitivity
    )
    result = Main.insertion_sort(result, sort_index)
    result = Main.relative_to_total(result)

    for widget in result_widgets:
        widget.destroy()
    frame = tkinter.LabelFrame(
        parent, text="Results for " + raw_formula, padx=10, pady=10
    )
    frame.grid(row=5, column=1, columnspan=2, padx=10, pady=20)
    result_widgets.append(frame)

    for column_index, header in enumerate(("Oxygen mass", "Proportion")):
        label = tkinter.Label(frame, text=header, padx=10, pady=10)
        label.grid(row=1, column=column_index + 1)
        result_widgets.append(label)

    for row_index, row in enumerate(result):
        for column_index in range(2):
            label = tkinter.Label(frame, text=row[column_index], padx=10)
            label.grid(row=row_index + 2, column=column_index + 1)
            result_widgets.append(label)


def save_spectrum_xls(spectrum):
    filename = filedialog.asksaveasfilename(
        initialdir="./../",
        title="Save as Excel file",
        filetypes=[("xls files", ".xls"), ("all files", ".*")],
    )
    if filename:
        xls_management.export_xls(spectrum, filename)


def save_spectrum_png(spectrum, raw_formula):
    filename = filedialog.asksaveasfilename(
        initialdir="./../",
        title="Save as PNG file",
        filetypes=[("png files", ".png"), ("all files", ".*")],
    )
    if filename:
        png_management.export_diag(spectrum, filename, raw_formula)


def direct_tab(parent):
    result_widgets = []

    def run_direct_calculation():
        execute_direct_calculation(
            parent,
            formula_entry.get(),
            resolution_entry.get(),
            sensitivity_entry.get(),
            sort_var.get(),
            result_widgets,
        )

    selection = tkinter.LabelFrame(parent, text="Selection", padx=10, pady=10)
    selection.grid(row=4, column=1, columnspan=2, padx=10, pady=10)

    tkinter.Label(selection, text="Molecular formula", padx=20).grid(row=1, column=1)
    formula_entry = tkinter.Entry(selection)
    formula_entry.grid(row=1, column=2, columnspan=2, padx=20)

    tkinter.Label(selection, text="Resolution", padx=20).grid(row=2, column=1)
    resolution_entry = tkinter.Entry(selection)
    resolution_entry.insert(0, "0.1")
    resolution_entry.grid(row=2, column=2, columnspan=2, padx=20)

    tkinter.Label(selection, text="Sensitivity", padx=20).grid(row=3, column=1)
    sensitivity_entry = tkinter.Entry(selection)
    sensitivity_entry.insert(0, "0.00001")
    sensitivity_entry.grid(row=3, column=2, columnspan=2, padx=20)

    tkinter.Button(selection, text="Compute", command=run_direct_calculation).grid(
        row=4, column=1
    )

    validation = tkinter.LabelFrame(parent, text="Validation", padx=10, pady=10)
    validation.grid(row=6, column=1, columnspan=2, padx=10, pady=10)
    sort_var = tkinter.IntVar()
    tkinter.Radiobutton(
        validation,
        text="Mass order",
        variable=sort_var,
        value=0,
        indicatoron=0,
        command=run_direct_calculation,
        width=20,
    ).grid(row=1, column=1)
    tkinter.Radiobutton(
        validation,
        text="Relative intensity order",
        variable=sort_var,
        value=1,
        indicatoron=0,
        command=run_direct_calculation,
        width=20,
    ).grid(row=2, column=1)


def inverse_tab(parent):
    result_widgets = []

    def import_measured_spectrum():
        spectrum_path_entry.delete(0, END)
        filename = filedialog.askopenfilename(
            initialdir="./../",
            title="Select file",
            filetypes=[("txt files", ".txt"), ("all files", ".*")],
        )
        if filename:
            spectrum_path_entry.insert(0, filename)

    def run_inverse_calculation():
        path = spectrum_path_entry.get()
        spectrum = Main.upload_spectrum(path) if path else []
        if not spectrum:
            messagebox.showinfo(
                "Missing or incorrect argument",
                "You need to import a measured spectrum file.",
            )
            import_measured_spectrum()
            path = spectrum_path_entry.get()
            spectrum = Main.upload_spectrum(path) if path else []
        if not spectrum:
            return
        oxygen_spec = [int(element) for element in oxygen_spec_entry.get().split(",")]
        execute_inverse_calculation(
            parent,
            formula_entry.get(),
            oxygen_spec,
            spectrum,
            resolution_entry.get(),
            sensitivity_entry.get(),
            sort_var.get(),
            result_widgets,
        )

    selection = tkinter.LabelFrame(parent, text="Selection", padx=10, pady=10)
    selection.grid(row=4, column=1, columnspan=2, padx=10, pady=10)

    tkinter.Label(selection, text="Molecular formula", padx=20).grid(row=1, column=1)
    formula_entry = tkinter.Entry(selection)
    formula_entry.grid(row=1, column=2, columnspan=2, padx=20)

    tkinter.Label(selection, text="Resolution", padx=20).grid(row=2, column=1)
    resolution_entry = tkinter.Entry(selection)
    resolution_entry.insert(0, "0.1")
    resolution_entry.grid(row=2, column=2, columnspan=2, padx=20)

    tkinter.Label(selection, text="Sensitivity", padx=20).grid(row=3, column=1)
    sensitivity_entry = tkinter.Entry(selection)
    sensitivity_entry.insert(0, "0.00001")
    sensitivity_entry.grid(row=3, column=2, columnspan=2, padx=20)

    oxygen_frame = tkinter.LabelFrame(
        selection, text="Oxygen enrichment", padx=10, pady=10
    )
    oxygen_frame.grid(row=4, column=1, columnspan=2, padx=10, pady=10)

    help_text = tkinter.StringVar()
    help_text.set(
        "Enter how many oxygens of each enriched type you want to solve for. "
        "Examples: one unknown oxygen site → 1; two sites that may differ → 1,1; "
        "three carboxyl groups with two distinct enriched oxygens each → 3,3."
    )
    tkinter.Message(
        oxygen_frame, textvariable=help_text, justify=CENTER, width=500
    ).grid(row=1, column=1, columnspan=3)

    tkinter.Label(
        oxygen_frame, text='Count of each enriched oxygen "type"'
    ).grid(row=2, column=1)
    oxygen_spec_entry = tkinter.Entry(oxygen_frame)
    oxygen_spec_entry.insert(0, "1")
    oxygen_spec_entry.grid(row=2, column=2, columnspan=2, padx=20)

    spectrum_path_entry = tkinter.Entry(selection)
    tkinter.Button(
        selection, text="Import measured spectrum", command=import_measured_spectrum
    ).grid(row=5, column=1, columnspan=2)
    tkinter.Button(selection, text="Compute", command=run_inverse_calculation).grid(
        row=6, column=1, columnspan=2
    )

    validation = tkinter.LabelFrame(parent, text="Validation", padx=10, pady=10)
    validation.grid(row=6, column=1, columnspan=2, padx=10, pady=10)
    sort_var = tkinter.IntVar()
    tkinter.Radiobutton(
        validation,
        text="Oxygen mass",
        variable=sort_var,
        value=0,
        indicatoron=0,
        command=run_inverse_calculation,
        width=20,
    ).grid(row=1, column=1)
    tkinter.Radiobutton(
        validation,
        text="Proportion",
        variable=sort_var,
        value=1,
        indicatoron=0,
        command=run_inverse_calculation,
        width=20,
    ).grid(row=2, column=1)


def main():
    """Start the mass spectrometer desktop application."""
    root = tkinter.Tk()
    root.title("Mass Spectrometer")

    global menu1, item1
    menu_bar = tkinter.Menu(root)
    menu1 = tkinter.Menu(menu_bar, tearoff="0")
    menu_bar.add_cascade(label="File", menu=menu1)

    item1 = tkinter.Menu(menu1, tearoff="0")
    menu1.add_cascade(label="Save as", menu=item1)
    menu1.add_command(label="See Spectrogram", state="disabled")
    item1.add_command(label=".xls file", state="disabled")
    item1.add_command(label=".png file", state="disabled")

    options_menu = tkinter.Menu(menu_bar, tearoff="0")
    menu_bar.add_cascade(label="Options", menu=options_menu)
    options_menu.add_command(
        label="Information on Isotopes", command=show_isotope_information
    )

    root.config(menu=menu_bar)

    tab_control = ttk.Notebook(root)
    tab_direct = ttk.Frame(tab_control)
    tab_inverse = ttk.Frame(tab_control)
    direct_tab(tab_direct)
    inverse_tab(tab_inverse)
    tab_control.add(tab_direct, text="Direct calculation")
    tab_control.add(tab_inverse, text="Inverse calculation")
    tab_control.grid()

    root.mainloop()


if __name__ == "__main__":
    main()