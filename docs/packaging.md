# Desktop bundles (PyInstaller)

Build a **single-file** app with PyInstaller on the OS you target (build Windows on Windows, Linux on Linux, macOS on macOS).

```bash
uv sync --group build
cd Interface
uv run python build_exe.py
```

| OS | Output |
|----|--------|
| Windows | `Interface/dist/interface.exe` (about 40–120 MiB) |
| Linux / macOS | `Interface/dist/interface` |

## First run

The bundle unpacks to a temp folder. On first start it copies `abondances/` and `spectrum_list.txt` **next to the binary** when they are missing. Keep the binary and those folders together after you edit abundances.

Startup is slower than `uv run python run_app.py` because of unpacking.

## Smoke check

**Windows (PowerShell):**

```powershell
$env:MASS_SPEC_SMOKE = "1"
$env:MASS_SPEC_SMOKE_OUT = "smoke.txt"
Start-Process -FilePath ".\interface.exe" -WorkingDirectory (Get-Location) -Wait
Get-Content smoke.txt
```

**Linux / macOS (bash):**

```bash
export MASS_SPEC_SMOKE=1
export MASS_SPEC_SMOKE_OUT=./smoke.txt
./interface
cat smoke.txt
```

Expect `frozen=True` and `abundances_exists=True`.

## Development paths

`paths.application_root()` uses the repository root when you run from source. In a frozen run it uses the folder that contains the app binary.

## GitHub Releases

Pushing a **version tag** triggers [`.github/workflows/release.yml`](../.github/workflows/release.yml):

1. On **Windows**, **Linux**, and **macOS** (arm64): pytest, PyInstaller build, smoke check  
2. One GitHub Release with a **zip per platform** and bare binaries  

Align the tag with `version` in `pyproject.toml` (for example tag `v0.5.0` and version `0.5.0`).

```bash
git push origin master
git tag v0.5.0
git push origin v0.5.0
```

Downloads appear under **Releases** on GitHub. The workflow does not run on ordinary pushes to `master`.

You can also run **Release** manually from the Actions tab (`workflow_dispatch`) and enter the tag name, as long as that tag points at the checked-out commit.

Linux builds use **glibc** (built on `ubuntu-latest`). They are not guaranteed on Alpine or other musl systems without a separate build.