# Windows executable

Build a **single file** with PyInstaller:

```bash
uv sync --group build
cd Interface
uv run python build_exe.py
```

Output: `Interface/dist/interface.exe` (about 40–120 MiB depending on the Python stack).

## First run

The exe unpacks to a temp folder. On first start it copies `abondances/` and `spectrum_list.txt` **next to the exe** when they are missing. Keep the exe and those folders together after you edit abundances.

Startup is slower than `uv run python run_app.py` because of unpacking.

## Smoke check

```powershell
$env:MASS_SPEC_SMOKE = "1"
$env:MASS_SPEC_SMOKE_OUT = "smoke.txt"
Start-Process -FilePath ".\interface.exe" -WorkingDirectory (Get-Location) -Wait
Get-Content smoke.txt
```

Expect `frozen=True` and `abundances_exists=True`.

## Development paths

`paths.application_root()` uses the repository root when you run from source. In a frozen run it uses the folder that contains `interface.exe`.