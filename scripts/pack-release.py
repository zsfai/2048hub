#!/usr/bin/env python3
"""Fixed deploy zip for manual releases.

Default profile (release): slim + fast — ~90 MB, finishes in a few seconds.

Usage:
  python scripts/pack-release.py
  python scripts/pack-release.py release
  python scripts/pack-release.py compact -o D:/tmp/2048hub.zip
  python scripts/pack-release.py full

Or from repo root on Windows:  pack.bat
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK_DEPLOY = Path(__file__).resolve().parent / "pack-deploy.py"
DEFAULT_ZIP = ROOT / "2048hub-deploy.zip"

# (pack-deploy flags…)
PROFILES: dict[str, tuple[str, ...]] = {
    "release": ("--slim", "--fast"),
    "compact": ("--slim",),
    "full": ("--full", "--fast"),
}

PROFILE_HELP = {
    "release": "Slim layout + no zip compression (~90 MB). Default for production upload.",
    "compact": "Slim + deflate (~60 MB). Smaller download, slightly slower pack.",
    "full": "All locale game assets, no compression (~400 MB). Use if slim breaks a locale.",
}


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Build 2048hub deploy zip using a fixed profile.",
    )
    ap.add_argument(
        "profile",
        nargs="?",
        default="release",
        choices=sorted(PROFILES),
        metavar="PROFILE",
        help="release (default) | compact | full",
    )
    ap.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_ZIP,
        help=f"Output zip path (default: {DEFAULT_ZIP.name} in repo root)",
    )
    args = ap.parse_args()

    out = args.output.resolve()
    flags = PROFILES[args.profile]
    cmd = [sys.executable, str(PACK_DEPLOY), *flags, str(out)]

    print(f"Profile: {args.profile} — {PROFILE_HELP[args.profile]}", flush=True)
    print("Running:", " ".join(cmd), flush=True)
    subprocess.check_call(cmd)
    print(f"Done: {out}", flush=True)


if __name__ == "__main__":
    main()