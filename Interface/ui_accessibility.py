"""Keyboard and screen-reader helpers within Tk/ttk limits."""
from __future__ import annotations

import os
import tkinter

from periodic_data import PERIODIC_TABLE

ACCESSIBILITY_HELP_TEXT = """Keyboard shortcuts

Direct and inverse tabs:
  F5 or Ctrl+Enter — run the calculation on the active tab
  Enter — run the calculation when focus is in a parameter field

Menus (mnemonics; press Alt first on Windows):
  Alt+F File, Alt+T Tools, Alt+H Help
  In File: E Export results, V View spectrum chart (after a direct run)
  In Tools: E Edit isotopic abundances
  In Help: A Accessibility, B About

Abundances editor:
  Use \"Find element\" to pick a symbol without the periodic grid
  Escape — close the current window
  Enter — apply changes in the element editor (when Apply is default)

Results:
  After a calculation, focus moves to the results table when possible.
  Use the table for screen readers and export; the chart is visual only.

Limits:
  Tk does not expose full ARIA-style names on every control.
  Tooltips carry extra field descriptions on hover.
  Set MASS_SPEC_A11Y_HIGH_CONTRAST=1 for higher-contrast hint text.

See docs/accessibility.md for more detail.
"""


def mnemonic_index(label: str, character: str) -> int:
    """Return a 0-based index in label for Menu underline= (case-insensitive)."""
    normalized = character.lower()
    for index, char in enumerate(label):
        if char.lower() == normalized:
            return index
    return 0


def add_menu_cascade(parent_menu, label: str, submenu, access_key: str) -> None:
    """Add a submenu with a keyboard mnemonic (Tk underline option)."""
    parent_menu.add_cascade(
        label=label,
        menu=submenu,
        underline=mnemonic_index(label, access_key),
    )


def add_menu_command(
    parent_menu,
    label: str,
    command,
    access_key: str | None = None,
    **kwargs,
) -> None:
    """Add a menu command; access_key selects the underlined letter."""
    if access_key is not None:
        kwargs["underline"] = mnemonic_index(label, access_key)
    parent_menu.add_command(label=label, command=command, **kwargs)


def high_contrast_enabled() -> bool:
    """Return True when the high-contrast theme env var is set."""
    value = os.environ.get("MASS_SPEC_A11Y_HIGH_CONTRAST", "").strip().lower()
    return value in ("1", "true", "yes", "on")


def collect_periodic_symbols() -> list[str]:
    """Symbols from the periodic layout, sorted for pickers (no placeholder ranges)."""
    seen: set[str] = set()
    symbols: list[str] = []
    for row in PERIODIC_TABLE:
        for symbol in row:
            if not symbol or "-" in symbol or symbol in seen:
                continue
            seen.add(symbol)
            symbols.append(symbol)
    return sorted(symbols, key=lambda item: (len(item), item))


class ToolTip:
    """Simple hover tooltip for widgets (not read by all screen readers)."""

    def __init__(self, widget, text: str, delay_ms: int = 400):
        self._widget = widget
        self._text = text
        self._delay_ms = delay_ms
        self._tip_window: tkinter.Toplevel | None = None
        self._after_id: str | None = None
        widget.bind("<Enter>", self._schedule, add=True)
        widget.bind("<Leave>", self._hide, add=True)
        widget.bind("<ButtonPress>", self._hide, add=True)

    def set_text(self, text: str) -> None:
        self._text = text

    def _schedule(self, _event=None):
        self._cancel_schedule()
        self._after_id = self._widget.after(self._delay_ms, self._show)

    def _cancel_schedule(self):
        if self._after_id is not None:
            self._widget.after_cancel(self._after_id)
            self._after_id = None

    def _show(self):
        self._after_id = None
        if self._tip_window or not self._text:
            return
        x = self._widget.winfo_rootx() + 12
        y = self._widget.winfo_rooty() + self._widget.winfo_height() + 4
        self._tip_window = tw = tkinter.Toplevel(self._widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tkinter.Label(
            tw,
            text=self._text,
            justify="left",
            background="#ffffe0",
            relief="solid",
            borderwidth=1,
            padx=6,
            pady=4,
            font=("Segoe UI", 9),
        )
        label.pack()

    def _hide(self, _event=None):
        self._cancel_schedule()
        if self._tip_window is not None:
            self._tip_window.destroy()
            self._tip_window = None


def describe_field(label: str, hint: str = "") -> str:
    """Build tooltip text from a visible label and optional hint."""
    if hint:
        return f"{label}. {hint}"
    return label


def attach_field_description(widget, label: str, hint: str = "") -> ToolTip:
    """Attach a tooltip so hover exposes label + hint text."""
    return ToolTip(widget, describe_field(label, hint))


def bind_run_shortcuts(widget, callback) -> None:
    """Bind F5 and Ctrl+Enter on a widget (usually the tab frame)."""
    widget.bind("<F5>", lambda _event: callback(), add=True)
    widget.bind("<Control-Return>", lambda _event: callback(), add=True)


def bind_compute_on_enter(entry, callback) -> None:
    """Run callback when Return is pressed in an entry."""
    entry.bind("<Return>", lambda _event: callback(), add=True)


def configure_dialog(
    dialog: tkinter.Toplevel,
    *,
    on_apply,
    on_cancel,
    first_focus: tkinter.Misc | None = None,
) -> None:
    """Modal dialog: Escape cancels, Return applies, optional initial focus."""
    dialog.bind("<Escape>", lambda _event: on_cancel(), add=True)
    dialog.bind("<Return>", lambda _event: on_apply(), add=True)

    if first_focus is not None:
        dialog.after_idle(first_focus.focus_set)


def show_accessibility_help(parent) -> None:
    """Show built-in accessibility notes."""
    from tkinter import messagebox

    messagebox.showinfo("Accessibility", ACCESSIBILITY_HELP_TEXT, parent=parent)