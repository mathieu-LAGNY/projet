"""Reusable Tk/ttk widgets for the mass spectrometer UI."""
from tkinter import END, BOTH, LEFT, RIGHT, VERTICAL, X, Y, ttk

from ui_theme import FORM_LABEL_WIDTH, PADDING

PERIODIC_TABLE = [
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


class StatusBar(ttk.Frame):
    """One-line status at the bottom of a window."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self._text = ttk.Label(self, text="Ready.", style="Status.TLabel", anchor="w")
        self._text.pack(fill=X)

    def set(self, message: str) -> None:
        self._text.configure(text=message)


class ResultPanel(ttk.Frame):
    """Scrollable table for calculation output."""

    def __init__(self, parent, title="Results", **kwargs):
        super().__init__(parent, **kwargs)
        self._title = title
        self._outer = ttk.LabelFrame(self, text=title, padding=PADDING)
        self._outer.pack(fill=BOTH, expand=True)  # fills ResultPanel frame
        self._outer.columnconfigure(0, weight=1)
        self._outer.rowconfigure(0, weight=1)

        self._tree_frame = ttk.Frame(self._outer)
        self._tree_frame.grid(row=0, column=0, sticky="nsew")
        self._tree_frame.columnconfigure(0, weight=1)
        self._tree_frame.rowconfigure(0, weight=1)

        self._tree = ttk.Treeview(self._tree_frame, show="headings", height=14)
        self._scroll = ttk.Scrollbar(
            self._tree_frame, orient=VERTICAL, command=self._tree.yview
        )
        self._tree.configure(yscrollcommand=self._scroll.set)
        self._tree.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid(row=0, column=1, sticky="ns")

        self._empty_label = ttk.Label(
            self._outer,
            text="Run a calculation to see peaks here.",
            style="Hint.TLabel",
        )
        self._empty_label.grid(row=0, column=0, sticky="nsew")

    def clear(self, subtitle: str | None = None) -> None:
        for child in self._tree.get_children():
            self._tree.delete(child)
        title = self._title if subtitle is None else f"{self._title} — {subtitle}"
        self._outer.configure(text=title)

    def show_rows(self, subtitle: str, columns: tuple[str, ...], rows: list) -> None:
        """Populate the tree; each row is a sequence matching columns."""
        self.clear(subtitle)
        if not rows:
            self._tree.grid_remove()
            self._scroll.grid_remove()
            self._empty_label.configure(text="No peaks matched the current settings.")
            self._empty_label.grid(row=0, column=0, sticky="nsew")
            return

        self._empty_label.grid_remove()
        self._tree.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid(row=0, column=1, sticky="ns")

        self._tree["columns"] = columns
        for col in columns:
            self._tree.heading(col, text=col)
            width = 140 if "intensity" in col.lower() or "proportion" in col.lower() else 120
            self._tree.column(col, width=width, anchor="center")

        for row in rows:
            display = []
            for cell in row:
                if isinstance(cell, float):
                    display.append(f"{cell:.6g}")
                else:
                    display.append(str(cell))
            self._tree.insert("", END, values=tuple(display))


def add_labeled_entry(
    parent, row: int, label: str, hint: str = "", width: int = 36
) -> ttk.Entry:
    """Add label + entry (+ optional hint) on consecutive grid rows."""
    ttk.Label(parent, text=label, width=FORM_LABEL_WIDTH, anchor="w").grid(
        row=row, column=0, sticky="w", padx=(0, PADDING), pady=(0, 4)
    )
    entry = ttk.Entry(parent, width=width)
    entry.grid(row=row, column=1, sticky="ew", pady=(0, 4))
    if hint:
        ttk.Label(parent, text=hint, style="Hint.TLabel", wraplength=420).grid(
            row=row + 1, column=1, sticky="w", pady=(0, PADDING)
        )
    return entry


def create_input_results_panes(parent) -> tuple[ttk.Frame, ttk.Frame]:
    """Split tab into a fixed-width form pane and an expanding results pane."""
    parent.columnconfigure(0, weight=1)
    parent.rowconfigure(0, weight=1)
    paned = ttk.PanedWindow(parent, orient="horizontal")
    paned.grid(row=0, column=0, sticky="nsew", padx=PADDING, pady=PADDING)

    form_host = ttk.Frame(paned, padding=PADDING)
    results_host = ttk.Frame(paned, padding=0)
    paned.add(form_host, weight=0)
    paned.add(results_host, weight=1)
    form_host.columnconfigure(1, weight=1)
    return form_host, results_host