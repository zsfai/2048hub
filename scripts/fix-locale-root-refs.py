#!/usr/bin/env python3
"""Fix one-level-short ../hub-bar.js and ../favicon.svg under locale game dirs."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
from hub_lang import FOLDER_LOCALES

LOCALES = FOLDER_LOCALES


def ups_to_root(depth_under_locale: int) -> str:
    return "../" * (depth_under_locale + 1)


def main() -> None:
    changed = 0
    for loc in LOCALES:
        lroot = ROOT / loc
        if not lroot.is_dir():
            continue
        for f in lroot.rglob("*.html"):
            if f.name != "index.html" and "index.html" not in f.name:
                pass
            if f == lroot / "index.html":
                continue
            rel = f.relative_to(lroot)
            depth = len(rel.parts) - 1
            if depth < 1:
                continue
            prefix = ups_to_root(depth)
            text = f.read_text(encoding="utf-8", errors="replace")
            new = text
            expected_hb = f'src="{prefix}hub-bar.js"'
            expected_fa = f'href="{prefix}favicon.svg"'
            new = re.sub(r'src="(?:\.\./)+hub-bar\.js"', expected_hb, new)
            new = re.sub(r'href="(?:\.\./)+favicon\.svg"', expected_fa, new)
            if new != text:
                f.write_text(new, encoding="utf-8")
                changed += 1
                print(f.relative_to(ROOT))
    print(f"Updated {changed} files")


if __name__ == "__main__":
    main()