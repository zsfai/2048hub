#!/usr/bin/env python3
"""Point locale HTML/CSS at canonical /{slug}/ paths for pruned assets."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse
import json
import re
from pathlib import Path

from _dedupe_lib import LOCALES, REPORTS, locale_game_path, root_game_path

# Match src/href/url() with relative paths we may rewrite
HREF_SRC = re.compile(
    r"""(?P<attr>(?:src|href))\s*=\s*(?P<q>["'])(?P<path>(?!https?://|/|#|data:)[^"']+)(?P=q)""",
    re.IGNORECASE,
)
CSS_URL = re.compile(
    r"""url\(\s*(?P<q>["']?)(?P<path>(?!https?://|/|data:)[^"')]+)(?P=q)\s*\)""",
    re.IGNORECASE,
)


def normalize_relpath(file_dir: str, raw: str) -> str:
    p = raw.replace("\\", "/").split("#", 1)[0].split("?", 1)[0]
    while p.startswith("./"):
        p = p[2:]
    parts: list[str] = []
    if file_dir and file_dir != ".":
        parts = [x for x in file_dir.split("/") if x]
    for seg in p.split("/"):
        if seg == "..":
            if parts:
                parts.pop()
        elif seg and seg != ".":
            parts.append(seg)
    return "/".join(parts)


def rewrite_text(
    text: str, slug: str, rel_paths: set[str], file_dir: str
) -> tuple[str, int]:
    changes = 0

    def fix_path(raw: str) -> str:
        nonlocal changes
        rel = normalize_relpath(file_dir, raw)
        if rel in rel_paths:
            changes += 1
            return f"/{slug}/{rel}"
        return raw

    def href_src_repl(m: re.Match) -> str:
        new_path = fix_path(m.group("path"))
        return f'{m.group("attr")}={m.group("q")}{new_path}{m.group("q")}'

    text = HREF_SRC.sub(href_src_repl, text)

    def css_repl(m: re.Match) -> str:
        q = m.group("q") or ""
        new_path = fix_path(m.group("path"))
        return f"url({q}{new_path}{q})"

    text = CSS_URL.sub(css_repl, text)
    return text, changes


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--manifest",
        type=Path,
        default=REPORTS / "locale-prune-applied.json",
    )
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not args.manifest.is_file():
        raise SystemExit(f"Missing manifest: {args.manifest}")

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    entries = manifest.get("entries") or []

    by_target: dict[tuple[str, str], set[str]] = {}
    for e in entries:
        key = (e["locale"], e["slug"])
        by_target.setdefault(key, set()).add(e["deleted_rel"])

    total_changes = 0
    for (loc, slug), rel_paths in sorted(by_target.items()):
        ldir = locale_game_path(loc, slug)
        if not ldir.is_dir():
            continue
        for path in sorted(ldir.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix.lower() not in {".html", ".css"} and path.name != "index.html":
                continue
            rel_file = path.relative_to(ldir).as_posix()
            file_dir = str(Path(rel_file).parent.as_posix())
            if file_dir == ".":
                file_dir = ""
            text = path.read_text(encoding="utf-8", errors="replace")
            new_text, n = rewrite_text(text, slug, rel_paths, file_dir)
            if n:
                total_changes += n
                from _dedupe_lib import ROOT

                print(f"{path.relative_to(ROOT)}: {n} refs")
                if not args.dry_run:
                    path.write_text(new_text, encoding="utf-8")

    print(f"Total reference updates: {total_changes}")


if __name__ == "__main__":
    main()