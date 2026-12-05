"""Shared ttk styling for the application."""
import tkinter
from tkinter import ttk

PADDING = 8
FORM_LABEL_WIDTH = 22


def apply_theme(root) -> ttk.Style:
    """Apply a consistent ttk theme and return the style object."""
    style = ttk.Style(root)
    try:
        style.theme_use("vista")
    except tkinter.TclError:
        try:
            style.theme_use("clam")
        except tkinter.TclError:
            pass

    style.configure("Title.TLabel", font=("Segoe UI", 11, "bold"))
    style.configure("Hint.TLabel", font=("Segoe UI", 9), foreground="#555555")
    style.configure("Status.TLabel", font=("Segoe UI", 9), padding=(4, 2))
    style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"))
    style.configure("TButton", padding=(10, 4))
    style.configure("Accent.TButton", padding=(12, 6))
    return style