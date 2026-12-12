#!/usr/bin/env python3
"""Flag root game JS that load relative image/audio paths (break on locale URLs without base)."""
from __future__ import annotations

import re
from pathlib import Path

from hub_lang import FOLDER_LOCALES

ROOT = Path(__file__).resolve().parents[1]

# Common patterns: load('x.png'), src = 'x.png', url("x.png"), new Audio('x.wav')
PAT = re.compile(
    r"""(?:load(?:Image|Sound)?|src|href|url|Audio|Image)\s*[\(=]\s*["']([^"']+\.(?:png|jpe?g|gif|webp|svg|mp3|wav|ogg|webm|mp4|json|wasm))["']""",
    re.I,
)
STR_ASSET = re.compile(
    r"""["']((?:[\w./-]+)\.(?:png|jpe?g|gif|webp|svg|mp3|wav|ogg|webm))["']"""
)


def game_slugs() -> list[str]:
    skip = set(FOLDER_LOCALES) | {
        "guides",
        "fonts",
        "scripts",
        "shared",
        "reports",
        "og",
        "node_modules",
    }
    return sorted(
        p.name
        for p in ROOT.iterdir()
        if p.is_dir() and p.name not in skip and (p / "index.html").is_file()
    )


def main() -> None:
    hits: list[tuple[str, str]] = []
    for slug in game_slugs():
        gdir = ROOT / slug
        for js in gdir.rglob("*.js"):
            if "node_modules" in js.parts or js.name.endswith(".min.js"):
                # still scan minified lightly via STR_ASSET only for short names
                pass
            try:
                text = js.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            # Skip huge runtime blobs except for short relative filenames
            if js.stat().st_size > 800_000:
                continue
            found = set()
            for m in PAT.finditer(text):
                found.add(m.group(1))
            for m in STR_ASSET.finditer(text):
                p = m.group(1)
                if p.startswith(("http://", "https://", "/", "data:")):
                    continue
                if p.count("/") <= 3 and not p.startswith(".."):
                    found.add(p)
            for p in sorted(found):
                if p.startswith(("http", "/", "data:")):
                    continue
                hits.append((str(js.relative_to(ROOT)), p))

    by_slug: dict[str, set[str]] = {}
    for f, p in hits:
        slug = f.split("/", 1)[0].split("\\", 1)[0]
        by_slug.setdefault(slug, set()).add(p)

    print(f"Relative asset string hits in root game JS: {len(hits)}")
    print(f"Games with relative assets: {len(by_slug)}")
    for slug in sorted(by_slug, key=lambda s: (-len(by_slug[s]), s)):
        assets = sorted(by_slug[slug])
        print(f"\n[{slug}] {len(assets)} relative names")
        for a in assets[:15]:
            print(f"  {a}")
        if len(assets) > 15:
            print(f"  ... +{len(assets) - 15}")

    # Check locale pages have <base href="/slug/">
    missing_base = []
    for loc in FOLDER_LOCALES:
        for slug in by_slug:
            idx = ROOT / loc / slug / "index.html"
            if not idx.is_file():
                continue
            t = idx.read_text(encoding="utf-8", errors="replace")
            if f'<base href="/{slug}/">' not in t and f"<base href=\"/{slug}/\">" not in t:
                if slug != "classic-2048":
                    missing_base.append(f"{loc}/{slug}")
    print(f"\nLocale games with relative JS assets but NO <base>: {len(missing_base)}")
    for x in missing_base[:30]:
        print(f"  {x}")


if __name__ == "__main__":
    main()