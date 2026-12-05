# Mass spectrometer (isotopic distribution calculator)

The GUI entry point is `Interface/interface.py`.

## Python libraries

- matplotlib
- tkinter
- pylab
- openpyxl
- numpy
- copy, math (standard library)

## Local setup with uv (recommended)

1. Install [uv](https://docs.astral.sh/uv/) if needed.
2. At the repository root, run `uv sync` to create `.venv` and install dependencies from `pyproject.toml`.
3. Start the application:

```bash
uv run python Interface/interface.py
```

Or:

```bash
uv run python run_app.py
```

The `abondances/` data folder and `spectrum_list.txt` resolve from the repository root. You do not need to run the program from `Interface/`.

Tests:

```bash
uv sync --group dev
uv run pytest
```

Managed pip dependencies: `matplotlib`, `numpy`, `openpyxl`. `tkinter` and the standard library come with your Python build.

Use **Tools → Edit isotopic abundances** to open the periodic-table editor. Click an element, edit values, and click **Validate** to save. That window also has **Open**, **Save**, and **Save as** for the abundances file.

After a direct calculation, use **File → Export results** for Excel or PNG, or **View spectrum chart** for the plot.

**Accessibility:** see [docs/accessibility.md](docs/accessibility.md). Use **Help → Accessibility** in the app for shortcuts. Set `MASS_SPEC_A11Y_HIGH_CONTRAST=1` for higher-contrast hint text.

Standalone executable: `uv sync --group build`, then `cd Interface` and `uv run python setup.py build`. The build bundles the `abondances` data folder via `include_files`.

Set `MASS_SPEC_LOG=DEBUG` to see inverse-calculation diagnostic logs on the console.

For cx_Freeze, run `python setup.py build` inside `Interface/`. A `build/` folder appears there. Copy `abondances/` into the bundle so the default data file is available.

## Manual setup (legacy)

Python 3.10 or newer with the libraries above also works. Run `interface.py` from `Interface/` if you do not use the path helpers at the repo root.

## Project layout

- `abondances/` — natural isotopic abundances (`abondances.txt`)
- `Interface/` — application code (`interface.py`, `Main.py`, `calcul_direct.py`, `calcul_inverse.py`, …)
- `TODO.txt` — meeting notes and follow-ups

## Future work

To add extra oxygen sites with 0% abundance in the data file, review import, UI, and calculation paths so zero-weight isotopes do not break the pipeline.

For inverse calculation, a bullet list of all valid oxygen specifications in the UI would make input clearer.

## Contact

Questions: m.lagny@laposte.net