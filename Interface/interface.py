#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tkinter GUI for direct and inverse mass spectrum calculations."""
import os
import sys
from functools import partial
from pathlib import Path

import tkinter
from tkinter import END, BOTH, W, E, NW, filedialog, messagebox, ttk, RIGHT, LEFT

from matplotlib.backend_bases import key_press_handler
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

import Main
import png_management
import xls_management
from calcul_direct import calculdirect
from calcul_inverse import problemeinverse
from app_logging import configure_logging
from paths import (
    abundances_dir,
    abundances_file,
    default_spectrum_file,
    ensure_writable_bundled_data,
    is_frozen,
    is_onefile_bundle,
    repo_root,
)
from periodic_data import PERIODIC_TABLE
from ui_accessibility import (
    add_menu_cascade,
    add_menu_command,
    attach_field_description,
    bind_compute_on_enter,
    bind_run_shortcuts,
    collect_periodic_symbols,
    configure_dialog,
    show_accessibility_help,
)
from ui_components import (
    ResultPanel,
    StatusBar,
    add_labeled_entry,
    create_input_results_panes,
)
from ui_theme import PADDING, apply_theme


class ExportMenus:
    """File menu items updated after a successful direct calculation."""

    def __init__(self, file_menu, save_as_menu, parent):
        self.file_menu = file_menu
        self.save_as_menu = save_as_menu
        self._parent = parent
        self._chart_master = parent
        self.last_result = None
        self.last_formula = ""

    def prompt_run_direct_first(self) -> None:
        messagebox.showinfo(
            "Export",
            "Run a direct calculation on the Direct calculation tab first.",
            parent=self._parent,
        )


def show_isotope_information(master=None):
    """Open the periodic-table editor for natural isotopic abundances."""
    window = tkinter.Toplevel(master)
    window.title("Isotopic abundances")
    window.minsize(720, 520)
    if master is not None:
        window.transient(master)

    session = {"catalog": None, "content": None, "path": None}

    header = ttk.Frame(window, padding=PADDING)
    header.pack(fill=tkinter.X)
    ttk.Label(header, text="Natural isotopic abundances", style="Title.TLabel").pack(
        anchor=W
    )
    path_label = ttk.Label(header, text="", style="Hint.TLabel", wraplength=680)
    path_label.pack(anchor=W, pady=(4, 0))

    toolbar = ttk.Frame(window, padding=(PADDING, 0))
    toolbar.pack(fill=tkinter.X)

    picker_frame = ttk.LabelFrame(window, text="Find element (keyboard)", padding=PADDING)
    picker_frame.pack(fill=tkinter.X, padx=PADDING, pady=(0, 4))
    element_picker = ttk.Combobox(
        picker_frame,
        values=collect_periodic_symbols(),
        width=14,
    )
    element_picker.pack(side=LEFT, padx=(0, 8))

    table_frame = ttk.Frame(window, padding=PADDING)
    table_frame.pack(fill=BOTH, expand=True)

    footer = ttk.Frame(window, padding=PADDING)
    footer.pack(fill=tkinter.X)

    def render_periodic_table(filename=None):
        if filename is None:
            filename = str(abundances_file())
        catalog, content = Main.load_abundances_bundle(filename)
        session["catalog"] = catalog
        session["content"] = content
        session["path"] = filename
        path_label.configure(text=f"File: {filename}")

        for widget in table_frame.winfo_children():
            widget.destroy()

        for row_index, row in enumerate(PERIODIC_TABLE):
            for column_index, symbol in enumerate(row):
                if symbol != "":
                    button = ttk.Button(
                        table_frame,
                        text=symbol,
                        width=4,
                        command=partial(
                            open_element_editor, session["content"], symbol
                        ),
                    )
                    button.grid(row=row_index, column=column_index, padx=1, pady=1)
                    attach_field_description(
                        button,
                        f"Element {symbol}",
                        "Open isotope editor for this element.",
                    )

    def open_element_editor(abundances, symbol):
        isotopes = abundances[symbol]
        if not isotopes:
            messagebox.showinfo(
                "No isotopes",
                f"Element {symbol} has no data in this file.",
                parent=window,
            )
            return

        dialog = tkinter.Toplevel(window)
        dialog.title(f"{symbol} — isotopic abundances")
        dialog.transient(window)
        dialog.grab_set()

        body = ttk.Frame(dialog, padding=PADDING)
        body.pack(fill=BOTH, expand=True)
        ttk.Label(
            body,
            text="Enter abundances (%). They must sum to 100.",
            style="Hint.TLabel",
        ).grid(row=0, column=0, columnspan=2, sticky=W, pady=(0, 8))

        percent_rows = Main.relative_to_total(isotopes)
        entries = []

        ttk.Label(body, text="Isotope", font=("Segoe UI", 9, "bold")).grid(
            row=1, column=0, padx=8
        )
        ttk.Label(body, text="Abundance (%)", font=("Segoe UI", 9, "bold")).grid(
            row=1, column=1, padx=8
        )

        for index in range(len(percent_rows)):
            mass_label = f"{symbol}-{round(percent_rows[index][0])}"
            ttk.Label(body, text=mass_label).grid(
                row=index + 2, column=0, padx=8, pady=2
            )
            entry = ttk.Entry(body, width=16)
            entry.grid(row=index + 2, column=1, padx=8, pady=2)
            entry.insert(0, str(percent_rows[index][1]))
            entries.append(entry)

        def validate_element():
            try:
                values = [float(entry.get()) for entry in entries]
            except ValueError:
                messagebox.showerror(
                    "Invalid input",
                    "Each abundance must be a number.",
                    parent=dialog,
                )
                return
            masses = [row[0] for row in percent_rows]
            try:
                Main.apply_element_edits(abundances, symbol, values, masses)
            except ValueError as error:
                messagebox.showerror("Invalid input", str(error), parent=dialog)
                return
            dialog.destroy()

        btn_row = ttk.Frame(dialog, padding=PADDING)
        btn_row.pack(fill=tkinter.X)
        apply_btn = ttk.Button(btn_row, text="Apply", command=validate_element)
        apply_btn.pack(side=RIGHT)
        ttk.Button(btn_row, text="Cancel", command=dialog.destroy).pack(
            side=RIGHT, padx=(0, 8)
        )
        configure_dialog(
            dialog,
            on_apply=validate_element,
            on_cancel=dialog.destroy,
            first_focus=entries[0] if entries else None,
        )

    def edit_picked_element():
        symbol = element_picker.get().strip()
        if not symbol:
            messagebox.showinfo(
                "No element",
                "Type or select an element symbol (for example O or Fe).",
                parent=window,
            )
            return
        if session["content"] is None:
            return
        open_element_editor(session["content"], symbol)

    ttk.Button(picker_frame, text="Edit element…", command=edit_picked_element).pack(
        side=LEFT
    )
    bind_compute_on_enter(element_picker, edit_picked_element)

    def upload_abundances_file():
        filename = filedialog.askopenfilename(
            parent=window,
            initialdir=str(abundances_dir()),
            title="Open abundances file",
            filetypes=[("Text files", ".txt"), ("All files", "*.*")],
        )
        if filename:
            render_periodic_table(filename)

    def save_abundances_file(save_as=False):
        if session["content"] is None or session["catalog"] is None:
            messagebox.showinfo("Nothing to save", "Load a file first.", parent=window)
            return
        if save_as:
            filename = filedialog.asksaveasfilename(
                parent=window,
                initialdir=str(abundances_dir()),
                title="Save abundances as",
                filetypes=[("Text files", ".txt"), ("All files", "*.*")],
            )
        else:
            filename = session["path"]
        if not filename:
            return
        if not save_as and filename == str(abundances_file()):
            if not messagebox.askyesno(
                "Overwrite default file",
                f"Save changes to the default abundances file?\n{filename}",
                parent=window,
            ):
                return
        try:
            Main.save_abundances_bundle(
                session["catalog"], session["content"], filename
            )
        except OSError as error:
            messagebox.showerror("Save failed", str(error), parent=window)
            return
        session["path"] = filename
        path_label.configure(text=f"File: {filename}")
        messagebox.showinfo("Saved", f"Abundances saved to:\n{filename}", parent=window)

    ttk.Button(toolbar, text="Open…", command=upload_abundances_file).pack(
        side=LEFT, padx=(0, 6)
    )
    ttk.Button(toolbar, text="Save", command=lambda: save_abundances_file(False)).pack(
        side=LEFT, padx=(0, 6)
    )
    ttk.Button(
        toolbar, text="Save as…", command=lambda: save_abundances_file(True)
    ).pack(side=LEFT)

    ttk.Button(
        footer,
        text="Save and close",
        style="Accent.TButton",
        command=lambda: (save_abundances_file(False), window.destroy()),
    ).pack(side=RIGHT)
    ttk.Button(footer, text="Close", command=window.destroy).pack(side=RIGHT, padx=(0, 8))

    window.bind("<Escape>", lambda _event: window.destroy())
    render_periodic_table()


def display_spectrum_chart(result, raw_formula, master=None):
    """Show an interactive bar chart for direct-calculation results."""
    window = tkinter.Toplevel(master)
    window.title(f"Spectrum — {raw_formula}")
    window.minsize(640, 480)
    if master is not None:
        window.transient(master)

    figure = png_management.create_direct_spectrum_figure(result, raw_formula)
    canvas = FigureCanvasTkAgg(figure, master=window)
    canvas.draw()
    toolbar = NavigationToolbar2Tk(canvas, window)
    toolbar.update()

    def on_key_press(event):
        key_press_handler(event, canvas, toolbar)

    canvas.mpl_connect("key_press_event", on_key_press)
    canvas.get_tk_widget().pack(side=tkinter.TOP, fill=BOTH, expand=True)
    ttk.Label(
        window,
        text=(
            "This chart is visual only. Use the results table or File → Export results "
            "for screen readers and data export. Use the matplotlib toolbar to zoom or save."
        ),
        style="Hint.TLabel",
        wraplength=600,
    ).pack(fill=tkinter.X, padx=PADDING, pady=4)


def execute_direct_calculation(
    raw_formula,
    resolution,
    sensitivity,
    sort_index,
    result_panel: ResultPanel,
    status_bar: StatusBar,
    export_menus=None,
    chart_master=None,
):
    if not raw_formula.strip():
        status_bar.set("Enter a molecular formula.")
        messagebox.showwarning("Missing input", "Enter a molecular formula.")
        return None
    try:
        molecule = Main.read_formula(raw_formula)
        sensitivity_value = float(sensitivity)
        resolution_value = float(resolution)
    except (ValueError, KeyError) as error:
        status_bar.set(f"Input error: {error}")
        messagebox.showerror("Invalid input", str(error))
        return None
    if molecule is None:
        status_bar.set("Enter a molecular formula.")
        return None

    result = Main.insertion_sort(
        calculdirect(molecule, resolution_value, sensitivity_value), sort_index
    )
    result_panel.show_rows(
        raw_formula.strip(),
        ("Mass", "Relative intensity", "Peaks"),
        result,
    )
    status_bar.set(
        f"Direct calculation: {len(result)} peak(s) for {raw_formula.strip()}.",
        announce=True,
    )
    result_panel.focus_results()

    if export_menus is not None:
        export_menus.last_result = result
        export_menus.last_formula = raw_formula.strip()
        export_menus.file_menu.delete(1)
        export_menus.save_as_menu.delete(0)
        export_menus.save_as_menu.delete(0)
        add_menu_command(
            export_menus.file_menu,
            "View spectrum chart",
            lambda: display_spectrum_chart(
                result, raw_formula.strip(), chart_master
            ),
            access_key="v",
        )
        add_menu_command(
            export_menus.save_as_menu,
            "Excel (.xlsx)…",
            lambda: save_spectrum_xls(result),
            access_key="e",
        )
        add_menu_command(
            export_menus.save_as_menu,
            "PNG image…",
            lambda: save_spectrum_png(result, raw_formula.strip()),
            access_key="p",
        )
    return result


def execute_inverse_calculation(
    raw_formula,
    oxygen_spec,
    measured_spectrum,
    resolution,
    sensitivity,
    sort_index,
    result_panel: ResultPanel,
    status_bar: StatusBar,
):
    if not raw_formula.strip():
        status_bar.set("Enter a molecular formula.")
        messagebox.showwarning("Missing input", "Enter a molecular formula.")
        return None
    try:
        molecule = Main.read_formula(raw_formula)
        sensitivity_value = float(sensitivity)
        resolution_value = float(resolution)
    except (ValueError, KeyError) as error:
        status_bar.set(f"Input error: {error}")
        messagebox.showerror("Invalid input", str(error))
        return None
    if molecule is None:
        status_bar.set("Enter a molecular formula.")
        return None

    result, _error_estimate = problemeinverse(
        molecule,
        oxygen_spec,
        measured_spectrum,
        resolution_value,
        sensitivity_value,
    )
    result = Main.insertion_sort(result, sort_index)
    result = Main.relative_to_total(result)
    result_panel.show_rows(
        raw_formula.strip(),
        ("Oxygen mass", "Proportion (%)"),
        result,
    )
    status_bar.set(
        f"Inverse calculation: {len(result)} oxygen pattern(s) for {raw_formula.strip()}.",
        announce=True,
    )
    result_panel.focus_results()
    return result


def save_spectrum_xls(spectrum):
    filename = filedialog.asksaveasfilename(
        initialdir=str(repo_root()),
        title="Export results to Excel",
        filetypes=[("Excel workbook", ".xlsx"), ("All files", "*.*")],
    )
    if filename:
        xls_management.export_xls(spectrum, filename)


def save_spectrum_png(spectrum, raw_formula):
    filename = filedialog.asksaveasfilename(
        initialdir=str(repo_root()),
        title="Export chart as PNG",
        filetypes=[("PNG image", ".png"), ("All files", "*.*")],
    )
    if filename:
        png_management.export_diag(spectrum, filename, raw_formula)


def direct_tab(parent, export_menus=None, status_bar: StatusBar | None = None):
    form_host, results_host = create_input_results_panes(parent)

    form = ttk.LabelFrame(form_host, text="Parameters", padding=PADDING)
    form.pack(fill=BOTH, expand=True)
    form.columnconfigure(1, weight=1)

    sort_bar = ttk.LabelFrame(results_host, text="Sort results", padding=(4, 4))
    sort_bar.pack(fill=tkinter.X, pady=(0, 4))

    result_panel = ResultPanel(results_host, title="Isotopic distribution")
    result_panel.pack(fill=BOTH, expand=True)
    ttk.Label(sort_bar, text="Sort by:").pack(side=LEFT, padx=(0, 8))
    sort_var = tkinter.IntVar(value=0)
    last_result_holder = {"rows": None, "formula": ""}

    formula_entry = add_labeled_entry(
        form,
        0,
        "Molecular formula",
        "Example: H2O, C6H12O6. Use standard chemical notation.",
    )
    resolution_entry = add_labeled_entry(
        form,
        2,
        "Resolution (u)",
        "Minimum spacing between distinct masses in the model.",
    )
    resolution_entry.insert(0, "0.1")
    sensitivity_entry = add_labeled_entry(
        form,
        4,
        "Sensitivity",
        "Peaks below this fraction of the base are omitted from the spectrum.",
    )
    sensitivity_entry.insert(0, "0.00001")

    def run_direct_calculation():
        rows = execute_direct_calculation(
            formula_entry.get(),
            resolution_entry.get(),
            sensitivity_entry.get(),
            sort_var.get(),
            result_panel,
            status_bar,
            export_menus,
            parent.winfo_toplevel(),
        )
        if rows is not None:
            last_result_holder["rows"] = rows
            last_result_holder["formula"] = formula_entry.get().strip()

    def resort_only():
        rows = last_result_holder["rows"]
        if rows is None:
            run_direct_calculation()
            return
        sorted_rows = Main.insertion_sort(rows, sort_var.get())
        result_panel.show_rows(
            last_result_holder["formula"],
            ("Mass", "Relative intensity", "Peaks"),
            sorted_rows,
        )

    ttk.Radiobutton(
        sort_bar,
        text="Mass",
        variable=sort_var,
        value=0,
        command=resort_only,
    ).pack(side=LEFT, padx=4)
    ttk.Radiobutton(
        sort_bar,
        text="Relative intensity",
        variable=sort_var,
        value=1,
        command=resort_only,
    ).pack(side=LEFT, padx=4)

    calc_button = ttk.Button(
        form,
        text="Calculate spectrum",
        style="Accent.TButton",
        command=run_direct_calculation,
    )
    calc_button.grid(row=6, column=0, columnspan=2, sticky=E, pady=(PADDING, 0))

    for entry in (formula_entry, resolution_entry, sensitivity_entry):
        bind_compute_on_enter(entry, run_direct_calculation)
    bind_run_shortcuts(parent, run_direct_calculation)
    bind_run_shortcuts(form, run_direct_calculation)


def inverse_tab(parent, status_bar: StatusBar | None = None):
    form_host, results_host = create_input_results_panes(parent)

    form = ttk.LabelFrame(form_host, text="Parameters", padding=PADDING)
    form.pack(fill=BOTH, expand=True)
    form.columnconfigure(1, weight=1)

    sort_bar = ttk.LabelFrame(results_host, text="Sort results", padding=(4, 4))
    sort_bar.pack(fill=tkinter.X, pady=(0, 4))

    result_panel = ResultPanel(results_host, title="Oxygen isotope solution")
    result_panel.pack(fill=BOTH, expand=True)
    ttk.Label(sort_bar, text="Sort by:").pack(side=LEFT, padx=(0, 8))
    sort_var = tkinter.IntVar(value=0)
    last_result_holder = {"rows": None, "formula": ""}

    formula_entry = add_labeled_entry(
        form,
        0,
        "Molecular formula",
        "Chemical formula for the molecule in the measured spectrum.",
    )
    resolution_entry = add_labeled_entry(
        form,
        2,
        "Resolution (u)",
        "Minimum spacing between distinct masses in the model.",
    )
    resolution_entry.insert(0, "0.1")
    sensitivity_entry = add_labeled_entry(
        form,
        4,
        "Sensitivity",
        "Peaks below this fraction of the base are omitted.",
    )
    sensitivity_entry.insert(0, "0.00001")

    oxygen_frame = ttk.LabelFrame(form, text="Enriched oxygen sites", padding=PADDING)
    oxygen_frame.grid(row=6, column=0, columnspan=2, sticky="ew", pady=PADDING)
    oxygen_frame.columnconfigure(1, weight=1)
    ttk.Label(
        oxygen_frame,
        text="Comma-separated counts per enriched type (e.g. 1 or 1,1 or 3,3).",
        style="Hint.TLabel",
        wraplength=360,
    ).grid(row=0, column=0, columnspan=2, sticky=W)
    ttk.Label(oxygen_frame, text="Oxygen types").grid(row=1, column=0, sticky=W, pady=4)
    oxygen_spec_entry = ttk.Entry(oxygen_frame, width=28)
    oxygen_spec_entry.insert(0, "1")
    oxygen_spec_entry.grid(row=1, column=1, sticky="ew", pady=4)
    attach_field_description(
        oxygen_spec_entry,
        "Oxygen types",
        "Comma-separated counts per enriched type (e.g. 1 or 1,1 or 3,3).",
    )

    ttk.Label(form, text="Measured spectrum").grid(
        row=8, column=0, sticky=NW, pady=4
    )
    spectrum_row = ttk.Frame(form)
    spectrum_row.grid(row=8, column=1, sticky="ew", pady=4)
    spectrum_row.columnconfigure(0, weight=1)
    spectrum_path_entry = ttk.Entry(spectrum_row)
    spectrum_path_entry.insert(0, str(default_spectrum_file()))
    spectrum_path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))
    attach_field_description(
        spectrum_path_entry,
        "Measured spectrum",
        "Path to a text file with mass and intensity pairs.",
    )

    def browse_spectrum():
        filename = filedialog.askopenfilename(
            parent=parent.winfo_toplevel(),
            initialdir=str(repo_root()),
            title="Select measured spectrum",
            filetypes=[("Text files", ".txt"), ("All files", "*.*")],
        )
        if filename:
            spectrum_path_entry.delete(0, END)
            spectrum_path_entry.insert(0, filename)
            status_bar.set(f"Spectrum file: {filename}")

    ttk.Button(spectrum_row, text="Browse…", command=browse_spectrum).grid(
        row=0, column=1
    )

    def run_inverse_calculation():
        path = spectrum_path_entry.get().strip()
        spectrum = Main.upload_spectrum(path) if path else []
        if not spectrum:
            status_bar.set("Choose a valid measured spectrum file.")
            messagebox.showwarning(
                "Missing spectrum",
                "The spectrum file is empty or could not be read. "
                "Use Browse to select an export file.",
            )
            return
        try:
            oxygen_spec = Main.parse_oxygen_spec(oxygen_spec_entry.get())
        except ValueError as error:
            status_bar.set(f"Input error: {error}")
            messagebox.showerror("Invalid input", str(error))
            return
        rows = execute_inverse_calculation(
            formula_entry.get(),
            oxygen_spec,
            spectrum,
            resolution_entry.get(),
            sensitivity_entry.get(),
            sort_var.get(),
            result_panel,
            status_bar,
        )
        if rows is not None:
            last_result_holder["rows"] = rows
            last_result_holder["formula"] = formula_entry.get().strip()

    def resort_inverse():
        rows = last_result_holder["rows"]
        if rows is None:
            run_inverse_calculation()
            return
        sorted_rows = Main.insertion_sort(rows, sort_var.get())
        result_panel.show_rows(
            last_result_holder["formula"] or "",
            ("Oxygen mass", "Proportion (%)"),
            sorted_rows,
        )

    ttk.Radiobutton(
        sort_bar, text="Oxygen mass", variable=sort_var, value=0, command=resort_inverse
    ).pack(side=LEFT, padx=4)
    ttk.Radiobutton(
        sort_bar, text="Proportion", variable=sort_var, value=1, command=resort_inverse
    ).pack(side=LEFT, padx=4)

    ttk.Button(
        form,
        text="Run inverse calculation",
        style="Accent.TButton",
        command=run_inverse_calculation,
    ).grid(row=10, column=0, columnspan=2, sticky=E, pady=(PADDING, 0))

    inverse_entries = (
        formula_entry,
        resolution_entry,
        sensitivity_entry,
        oxygen_spec_entry,
        spectrum_path_entry,
    )
    for entry in inverse_entries:
        bind_compute_on_enter(entry, run_inverse_calculation)
    bind_run_shortcuts(parent, run_inverse_calculation)
    bind_run_shortcuts(form, run_inverse_calculation)


def _run_packaging_smoke_check() -> None:
    """Write path checks and exit when MASS_SPEC_SMOKE=1 (frozen build verification)."""
    if os.environ.get("MASS_SPEC_SMOKE") != "1":
        return
    lines = [
        f"frozen={is_frozen()}",
        f"onefile={is_onefile_bundle()}",
        f"root={repo_root()}",
        f"abundances_exists={abundances_file().is_file()}",
        f"spectrum_exists={default_spectrum_file().is_file()}",
    ]
    report = "\n".join(lines) + "\n"
    smoke_out = os.environ.get("MASS_SPEC_SMOKE_OUT")
    if smoke_out:
        Path(smoke_out).write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    ok = abundances_file().is_file()
    sys.exit(0 if ok else 2)


def main():
    """Start the mass spectrometer desktop application."""
    configure_logging()
    ensure_writable_bundled_data()
    _run_packaging_smoke_check()
    root = tkinter.Tk()
    root.title("Mass Spectrometer — Isotopic distribution")
    root.minsize(960, 640)
    apply_theme(root)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)

    menu_bar = tkinter.Menu(root)
    file_menu = tkinter.Menu(menu_bar, tearoff=0)
    add_menu_cascade(menu_bar, "File", file_menu, "f")

    save_as_menu = tkinter.Menu(file_menu, tearoff=0)
    add_menu_cascade(file_menu, "Export results", save_as_menu, "e")
    export_menus = ExportMenus(file_menu, save_as_menu, root)
    add_menu_command(
        file_menu,
        "View spectrum chart",
        export_menus.prompt_run_direct_first,
        access_key="v",
    )
    add_menu_command(
        save_as_menu,
        "Excel (.xlsx)…",
        export_menus.prompt_run_direct_first,
        access_key="e",
    )
    add_menu_command(
        save_as_menu,
        "PNG image…",
        export_menus.prompt_run_direct_first,
        access_key="p",
    )

    tools_menu = tkinter.Menu(menu_bar, tearoff=0)
    add_menu_cascade(menu_bar, "Tools", tools_menu, "t")
    add_menu_command(
        tools_menu,
        "Edit isotopic abundances…",
        lambda: show_isotope_information(root),
        access_key="e",
    )

    help_menu = tkinter.Menu(menu_bar, tearoff=0)
    add_menu_cascade(menu_bar, "Help", help_menu, "h")
    add_menu_command(
        help_menu,
        "Accessibility…",
        lambda: show_accessibility_help(root),
        access_key="a",
    )
    add_menu_command(
        help_menu,
        "About",
        lambda: messagebox.showinfo(
            "About",
            "Mass Spectrometer\n"
            "Direct and inverse isotopic distribution calculations.\n\n"
            "Set MASS_SPEC_LOG=DEBUG for detailed logs in the console.\n"
            "Set MASS_SPEC_A11Y_HIGH_CONTRAST=1 for higher-contrast hints.\n\n"
            "See docs/accessibility.md for keyboard help.",
            parent=root,
        ),
        access_key="b",
    )

    root.config(menu=menu_bar)

    body = ttk.Frame(root)
    body.grid(row=0, column=0, sticky="nsew")
    body.columnconfigure(0, weight=1)
    body.rowconfigure(0, weight=1)

    tab_control = ttk.Notebook(body)
    tab_control.grid(row=0, column=0, sticky="nsew", padx=PADDING, pady=PADDING)

    status_bar = StatusBar(body)
    status_bar.grid(row=1, column=0, sticky="ew")

    tab_direct = ttk.Frame(tab_control)
    tab_inverse = ttk.Frame(tab_control)
    direct_tab(tab_direct, export_menus, status_bar)
    inverse_tab(tab_inverse, status_bar)
    tab_control.add(tab_direct, text="Direct calculation")
    tab_control.add(tab_inverse, text="Inverse calculation")

    status_bar.set("Ready — enter a formula and run a calculation.")
    root.mainloop()


if __name__ == "__main__":
    main()