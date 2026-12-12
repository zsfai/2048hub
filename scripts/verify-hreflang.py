#!/usr/bin/env python3
"""Fail if any game index.html hreflang set does not match hub_lang.game_hreflang_urls."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from hub_lang import game_hreflang_urls

ROOT = Path(__file__).resolve().parents[1]
HREF_RE = re.compile(
    r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"\s*/?>',
    re.I,
)


def game_slugs() -> list[str]:
    ja = ROOT / "ja"
    skip = {"guides"}
    return sorted(
        p.name
        for p in ja.iterdir()
        if p.is_dir()
        and p.name not in skip
        and (ROOT / p.name).is_dir()
        and (ja / p.name / "index.html").is_file()
    )


def expected(slug: str) -> dict[str, str]:
    urls = game_hreflang_urls(slug)
    out = dict(urls)
    out["x-default"] = urls["en"]
    return out


def actual(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    return {m.group(1): m.group(2) for m in HREF_RE.finditer(text)}


def main() -> int:
    bases = [ROOT, ROOT / "ja", ROOT / "es", ROOT / "fr", ROOT / "it"]
    errors: list[str] = []
    for slug in game_slugs():
        exp = expected(slug)
        for base in bases:
            p = base / slug / "index.html"
            if not p.is_file():
                continue
            got = actual(p)
            for code, url in exp.items():
                if got.get(code) != url:
                    errors.append(
                        f"{p.relative_to(ROOT)}: hreflang={code!r} expected {url!r} got {got.get(code)!r}"
                    )
            for code in got:
                if code not in exp:
                    errors.append(f"{p.relative_to(ROOT)}: unexpected hreflang {code!r}")
    if errors:
        print(chr(10).join(errors))
        print(f"{chr(10)}{len(errors)} hreflang mismatch(es)")
        return 1
    print("hreflang OK for all localized game index pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
