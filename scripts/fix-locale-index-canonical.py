#!/usr/bin/env python3
"""Locale game index.html: absolute /{slug}/ refs + <base> for slim deploy."""
from __future__ import annotations

import re
from pathlib import Path

from hub_lang import FOLDER_LOCALES, SITE

ROOT = Path(__file__).resolve().parents[1]
WAVE2 = frozenset({"pt", "de", "tr", "ko"})
# Base breaks ?mode=daily on locale classic-2048 (resolves against /classic-2048/).
# Construct 3 ignores <base> and uses location.pathname — needs a full local tree.
BASE_SKIP_SLUGS = frozenset({"classic-2048", "card-2048", "2048-remastered"})
CONSTRUCT_SLUGS = frozenset({"card-2048", "2048-remastered"})

HREF_SRC = re.compile(
    r"""(?P<attr>(?:src|href))\s*=\s*(?P<q>["'])(?P<path>(?!https?://|/|#|data:|mailto:|javascript:)[^"']+)(?P=q)""",
    re.IGNORECASE,
)
HAS_BASE = re.compile(r"<base\s+href=", re.I)
DAILY_REL = re.compile(r'href="\?mode=daily"')


def hub_root_path(raw: str) -> str | None:
    """../../hub-foo.js -> /hub-foo.js"""
    if not raw.startswith("../"):
        return None
    parts = [p for p in raw.replace("\\", "/").split("/") if p]
    while parts and parts[0] == "..":
        parts.pop(0)
    if not parts:
        return None
    head = parts[0]
    if not (head.startswith("hub-") or head == "fonts"):
        return None
    return "/" + "/".join(parts)


def fix_index(html: str, slug: str) -> tuple[str, int]:
    n = 0

    def repl(m: re.Match) -> str:
        nonlocal n
        raw = m.group("path")
        if raw.startswith("?"):
            return m.group(0)
        hub = hub_root_path(raw)
        if hub:
            if hub != raw and not raw.startswith("/"):
                n += 1
                return f'{m.group("attr")}={m.group("q")}{hub}{m.group("q")}'
            return m.group(0)
        if raw.startswith("../"):
            return m.group(0)
        n += 1
        return f'{m.group("attr")}={m.group("q")}/{slug}/{raw}{m.group("q")}'

    return HREF_SRC.sub(repl, html), n


def inject_base(html: str, slug: str) -> tuple[str, int]:
    if slug in BASE_SKIP_SLUGS or HAS_BASE.search(html):
        return html, 0
    new = re.sub(
        r"(<head[^>]*>)",
        rf'\1\n  <base href="/{slug}/">',
        html,
        count=1,
        flags=re.I,
    )
    return new, 1 if new != html else 0


def fix_daily_challenge(html: str, locale: str, slug: str) -> tuple[str, int]:
    if slug != "classic-2048":
        return html, 0
    url = f'{SITE}/{locale}/{slug}/?mode=daily'
    new, n = DAILY_REL.subn(f'href="{url}"', html)
    return new, n


def iter_game_indexes(loc: str):
    lroot = ROOT / loc
    if not lroot.is_dir():
        return
    for idx in sorted(lroot.rglob("index.html")):
        if idx.parent == lroot:
            continue
        rel = idx.relative_to(lroot)
        if len(rel.parts) < 2:
            continue
        slug = rel.parts[0]
        if slug in {"guides"}:
            continue
        if slug == "parity" and len(rel.parts) > 2:
            continue
        yield idx, slug


def main() -> None:
    ref_total = base_total = daily_total = 0
    files = 0
    locales = sorted(set(FOLDER_LOCALES))
  # wave2 first pass already done; run all locales for base + any stragglers
    for loc in locales:
        for idx, slug in iter_game_indexes(loc):
            text = idx.read_text(encoding="utf-8", errors="replace")
            new = text
            n = 0
            # Construct games must keep relative scripts + local assets.
            if loc in WAVE2 and slug not in CONSTRUCT_SLUGS:
                new, n = fix_index(new, slug)
            new, bn = inject_base(new, slug)
            new, dn = fix_daily_challenge(new, loc, slug)
            if new != text:
                idx.write_text(new, encoding="utf-8")
                changes = n + bn + dn
                print(f"{idx.relative_to(ROOT)}: refs={n} base={bn} daily={dn}")
                ref_total += n
                base_total += bn
                daily_total += dn
                files += 1
    print(
        f"Updated {files} files — refs={ref_total}, base={base_total}, daily={daily_total}"
    )


if __name__ == "__main__":
    main()