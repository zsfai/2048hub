#!/usr/bin/env python3
"""Static check: locale game index.html asset URLs under slim deploy rules."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urljoin

from hub_lang import FOLDER_LOCALES

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://2048hub.com"

HREF_SRC = re.compile(
    r"""(?:src|href)\s*=\s*(?P<q>["'])(?P<path>[^"']+)(?P=q)""",
    re.I,
)
BASE_RE = re.compile(
    r'<base\s+href\s*=\s*(?P<q>["\'])(?P<path>[^"\']+)(?P=q)',
    re.I,
)
SKIP_PREFIX = ("http://", "https://", "//", "#", "mailto:", "javascript:", "data:")


def iter_indexes():
    for loc in FOLDER_LOCALES:
        lroot = ROOT / loc
        for idx in sorted(lroot.rglob("index.html")):
            if idx.parent == lroot or idx.parent.name == "guides":
                continue
            rel = idx.relative_to(lroot)
            if len(rel.parts) < 2:
                continue
            slug = rel.parts[0]
            if slug == "parity" and len(rel.parts) > 2:
                continue
            yield idx, loc, slug


def resolve(page_url: str, base_href: str | None, raw: str) -> str:
    raw = raw.strip()
    if raw.startswith(SKIP_PREFIX):
        return raw
    if raw.startswith("/"):
        return SITE + raw.split("?")[0].split("#")[0]
    base = base_href or page_url
    if not base.endswith("/"):
        base += "/"
    return urljoin(base, raw.split("?")[0].split("#")[0])


def main() -> None:
    bad: list[tuple[str, str, str, str]] = []
    checked = 0
    for idx, loc, slug in iter_indexes():
        text = idx.read_text(encoding="utf-8", errors="replace")
        page = f"{SITE}/{loc}/{slug}/"
        bm = BASE_RE.search(text)
        base = bm.group("path") if bm else None
        if base and not base.startswith(("http://", "https://", "/")):
            base = urljoin(page, base)
        elif base and base.startswith("/"):
            base = SITE + base
        for m in HREF_SRC.finditer(text):
            raw = m.group("path").strip()
            if raw.startswith(SKIP_PREFIX) or raw.startswith("?"):
                continue
            if raw.startswith("../") and "hub-" in raw:
                continue
            resolved = resolve(page, base, raw)
            if not resolved.startswith(SITE):
                continue
            path = resolved[len(SITE) :]
            checked += 1
            ok = (
                path.startswith(f"/{slug}/")
                or path.startswith("/hub-")
                or path.startswith("/favicon")
                or path.startswith("/fonts/")
            )
            if not ok and not path.startswith(f"/{loc}/"):
                bad.append((str(idx.relative_to(ROOT)), raw, path, slug))
    print(f"Checked {checked} relative refs in locale game indexes")
    print(f"Bad (not /{{slug}}/ or /hub-*): {len(bad)}")
    by_file: dict[str, list] = {}
    for row in bad:
        by_file.setdefault(row[0], []).append(row)
    for f in sorted(by_file)[:40]:
        print(f"\n{f}:")
        for _, raw, path, slug in by_file[f][:8]:
            print(f"  {raw!r} -> {path}")
    if len(by_file) > 40:
        print(f"\n... and {len(by_file) - 40} more files")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()