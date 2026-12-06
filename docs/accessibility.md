# Accessibility

This application is a **Tkinter** desktop tool. Screen reader and keyboard support depend on your OS and Tk build. We improve usability within those limits.

## Keyboard

| Action | Keys |
|--------|------|
| Run calculation (active tab) | **F5** or **Ctrl+Enter** |
| Run from a parameter field | **Enter** |
| Menu bar (mnemonics) | **Alt+F** File, **Alt+T** Tools, **Alt+H** Help, then the underlined letter in the open menu |
| File submenu | **E** Export results, **V** View spectrum chart (after a direct run) |
| Tools submenu | **E** Edit isotopic abundances |
| Help submenu | **A** Accessibility, **B** About |
| Close a dialog | **Escape** |
| Apply in element editor | **Enter** (when the dialog is open) |
| Switch notebook tabs | **Ctrl+Tab** / **Ctrl+Page Down** (platform dependent) |

## Results and chart

- Numeric results appear in the **table** on each tab. Focus moves there after a successful run when possible.
- **File → Export results** saves Excel or PNG after a direct calculation.
- The **spectrum chart** is visual. Use the table or Excel export if you rely on a screen reader.

## Isotopic abundances

- Open **Tools → Edit isotopic abundances**.
- Use **Find element** (list) if tabbing through the periodic grid is difficult.
- Grid buttons show the element symbol; tooltips repeat the symbol.

## High contrast

Set environment variable `MASS_SPEC_A11Y_HIGH_CONTRAST=1` before launch for darker hint text and slightly larger fonts.

## Screen readers

- Field **tooltips** add label and hint text on hover. Narrator and NVDA coverage varies.
- **Status** messages also use error dialogs for important failures.
- Full WCAG 2.2 AA is not targeted for this Tk stack.

## Manual check (Windows)

1. Turn on **Narrator** (Win+Ctrl+Enter).
2. Complete a direct calculation with the keyboard only.
3. Open abundances and edit an element via **Find element**.

Report issues to the project contact in `README.md`.