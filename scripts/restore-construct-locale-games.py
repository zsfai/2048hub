#!/usr/bin/env python3
"""Restore Construct game assets under pt/de/tr/ko and use relative script paths.

Construct 3 sets runtime baseUrl from location.pathname (ignores <base>).
Locale pages therefore need a full local game tree + relative scripts/main.js.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAVE2 = ("pt", "de", "tr", "ko")
GAMES = ("card-2048", "2048-remastered")

SKIP_COPY_NAMES = {".git", "node_modules"}


def copy_assets(src: Path, dst: Path) -> int:
    """Copy everything from src into dst except index.html (keep localized shell)."""
    n = 0
    for path in src.rglob("*"):
        if not path.is_file():
            continue
        if any(p in SKIP_COPY_NAMES for p in path.parts):
            continue
        rel = path.relative_to(src)
        if rel.as_posix() == "index.html":
            continue
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, out)
        n += 1
    return n


def fix_index(html: str, slug: str) -> str:
    # Drop <base> — Construct ignores it and it confuses relative URLs.
    html = re.sub(r'\n?\s*<base\s+href="/[^"]+/">\s*', "\n", html, count=1)
    # Absolute game assets -> relative
    html = html.replace(f'href="/{slug}/', 'href="')
    html = html.replace(f"href='/{slug}/", "href='")
    html = html.replace(f'src="/{slug}/', 'src="')
    html = html.replace(f"src='/{slug}/", "src='")
    # Hub scripts
    html = re.sub(
        r'src="/(hub-[^"]+\.js)"',
        r'src="../../\1"',
        html,
    )
    html = re.sub(
        r"src='/(hub-[^']+\.js)'",
        r"src='../../\1'",
        html,
    )
    return html


def main() -> None:
    for slug in GAMES:
        src = ROOT / slug
        if not src.is_dir():
            print("missing root", slug)
            continue
        for loc in WAVE2:
            dst = ROOT / loc / slug
            dst.mkdir(parents=True, exist_ok=True)
            n = copy_assets(src, dst)
            idx = dst / "index.html"
            if idx.is_file():
                text = idx.read_text(encoding="utf-8", errors="replace")
                new = fix_index(text, slug)
                if new != text:
                    idx.write_text(new, encoding="utf-8")
                    print(f"{loc}/{slug}: restored {n} files, fixed index.html")
                else:
                    print(f"{loc}/{slug}: restored {n} files, index unchanged")
            else:
                print(f"{loc}/{slug}: restored {n} files, NO index.html")


if __name__ == "__main__":
    main()