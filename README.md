# Mass spectrometer (isotopic distribution calculator)

Desktop GUI for direct and inverse isotopic distribution calculations.

## Quick start

```bash
uv sync --group dev
uv run python run_app.py
```

Or: `uv run python Interface/interface.py` (with `Interface/` on `PYTHONPATH`, as pytest does).

Data files `abondances/` and `spectrum_list.txt` live at the repository root.

## Tests

```bash
uv run pytest
```

## Features (UI)

- **Tools → Edit isotopic abundances** — periodic table editor (Open / Save / Save as).
- **File → Export results** — Excel or PNG after a direct calculation.
- **Help → Accessibility** — keyboard shortcuts; see [docs/accessibility.md](docs/accessibility.md).

Environment: `MASS_SPEC_LOG=DEBUG` for console logs; `MASS_SPEC_A11Y_HIGH_CONTRAST=1` for higher-contrast hints.

## Frozen desktop app

```bash
uv sync --group build
cd Interface
uv run python build_exe.py
```

On Windows the output is `Interface/dist/interface.exe`. On Linux and macOS it is `Interface/dist/interface`. Details: [docs/packaging.md](docs/packaging.md).

Official builds: push a tag `v0.5.0` (match `pyproject.toml` version) to create a [GitHub Release](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) with Windows, Linux, and macOS (arm64) zips and binaries.

## Maintenance

- **Dependencies:** run `uv lock --upgrade` (or upgrade named packages), then `uv sync --group dev` and `uv run pytest`.
- **GitHub Actions:** Dependabot opens monthly PRs for Actions and Python deps. Merge when CI is green.
- **Releases:** bump `version` in `pyproject.toml`, commit, tag `v<version>`, and push the tag to build new binaries.

## Layout

| Path | Role |
|------|------|
| `Interface/` | Application code (`interface.py`, `Main.py`, `calcul_*.py`, UI helpers) |
| `abondances/` | Natural isotopic abundances (`abondances.txt`) |
| `spectrum_list.txt` | Default measured spectrum for inverse mode |
| `tests/` | pytest suite |
| `scripts/` | Release packaging helpers (CI) |
| `docs/` | Accessibility and packaging notes |
| `TODO.txt` | Follow-ups |

Calculation cores `calcul_direct.py` and `calcul_inverse.py` keep legacy French comments by project convention.

## Contact

m.lagny@laposte.net