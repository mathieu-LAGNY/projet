#!/usr/bin/env python3
"""Create a release zip with the frozen app and a short README."""
from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

PLATFORM_TITLES = {
    "windows-x64": "Windows x64",
    "linux-x64": "Linux x64 (glibc, built on Ubuntu)",
    "macos-arm64": "macOS Apple Silicon (arm64)",
    "macos-x64": "macOS Intel (x64)",
}


def readme_text(version: str, platform_id: str, source_url: str) -> str:
    title = PLATFORM_TITLES.get(platform_id, platform_id)
    lines = [
        f"Mass Spectrometer {version} — {title}",
        "",
        "Run the application binary in this archive.",
        "On first start, default abundances and spectrum data are copied next to",
        "the binary when they are missing.",
        "",
    ]
    if platform_id.startswith("windows"):
        lines.extend(
            [
                "Windows may show SmartScreen for an unsigned app.",
                "Use More info → Run anyway if you trust this build.",
                "",
            ]
        )
    elif platform_id.startswith("macos"):
        lines.extend(
            [
                "macOS may block an unsigned app on first open.",
                "Use Right-click → Open, or allow it in System Settings → Privacy.",
                "",
            ]
        )
    lines.append(f"Source: {source_url}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--platform", required=True, dest="platform_id")
    parser.add_argument("--executable", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--source-url", required=True)
    args = parser.parse_args()
    exe = args.executable.resolve()
    if not exe.is_file():
        raise SystemExit(f"Executable not found: {exe}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    text = readme_text(args.version, args.platform_id, args.source_url)
    with zipfile.ZipFile(args.out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(exe, exe.name)
        zf.writestr("README.txt", text)
    print(f"Wrote: {args.out}")


if __name__ == "__main__":
    main()