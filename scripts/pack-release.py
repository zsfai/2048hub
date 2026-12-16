#!/usr/bin/env python3
"""Fixed deploy zip for 2048 Hub.

This command always builds the same production package:
  full locale game trees, no zip compression, output 2048hub-deploy.zip
  in the repo root.

Usage:
  python scripts/pack-release.py
  pack.bat
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK_DEPLOY = Path(__file__).resolve().parent / "pack-deploy.py"
DEFAULT_ZIP = ROOT / "2048hub-deploy.zip"


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Build the fixed 2048hub deploy zip: full tree, no compression.",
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
    cmd = [sys.executable, str(PACK_DEPLOY), "--full", "--fast", str(out)]
    print("Fixed pack: full locale trees, no compression", flush=True)
    print("Running:", " ".join(cmd), flush=True)
    subprocess.check_call(cmd)
    print(f"Done: {out}", flush=True)


if __name__ == "__main__":
    main()
