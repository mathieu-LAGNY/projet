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

## GitHub Releases

Pushing a **version tag** triggers [`.github/workflows/release.yml`](../.github/workflows/release.yml):

1. pytest on Windows  
2. Build `interface.exe` and run the smoke check  
3. Publish a GitHub Release with the `.exe` and a **`.zip`** (`README.txt` inside)

Align the tag with `version` in `pyproject.toml` (for example tag `v0.5.0` and version `0.5.0`).

```bash
git push origin master
git tag v0.5.0
git push origin v0.5.0
```

Downloads appear under **Releases** on GitHub. The workflow does not run on ordinary pushes to `master`.

You can also run **Release** manually from the Actions tab (`workflow_dispatch`) and enter the tag name, as long as that tag points at the checked-out commit.