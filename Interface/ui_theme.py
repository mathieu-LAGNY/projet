"""Shared ttk styling for the application."""
import tkinter
from tkinter import ttk

from ui_accessibility import high_contrast_enabled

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

    high_contrast = high_contrast_enabled()
    hint_size = 10 if high_contrast else 9
    hint_color = "#1a1a1a" if high_contrast else "#555555"
    base_size = 10 if high_contrast else 9

    style.configure("Title.TLabel", font=("Segoe UI", 11, "bold"))
    style.configure("Hint.TLabel", font=("Segoe UI", hint_size), foreground=hint_color)
    style.configure("Status.TLabel", font=("Segoe UI", base_size), padding=(4, 2))
    style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"))
    style.configure("TButton", padding=(10, 4))
    style.configure("Accent.TButton", padding=(12, 6))
    return style