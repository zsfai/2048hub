#!/usr/bin/env python3
"""Remove locale copies that are byte-identical to the English game root."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from _dedupe_lib import (
    REPORTS,
    LOCALES,
    file_hash,
    game_slugs,
    is_asset_relpath,
    locale_game_path,
    root_game_path,
)


def candidates(
    slug: str, locale: str, mode: str
) -> list[Path]:
    root = root_game_path(slug)
    ldir = locale_game_path(locale, slug)
    if not root.is_dir() or not ldir.is_dir():
        return []
    out: list[Path] = []
    for f in ldir.rglob("*"):
        if not f.is_file() or f.name == "index.html":
            continue
        rel = f.relative_to(ldir).as_posix()
        if mode == "2a" and not is_asset_relpath(rel):
            continue
        rootf = root / rel
        if not rootf.is_file():
            continue
        if file_hash(f) != file_hash(rootf):
            continue
        out.append(f)
    return sorted(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", action="append", help="Game slug (repeatable)")
    ap.add_argument("--locale", choices=LOCALES, action="append")
    ap.add_argument("--all", action="store_true", help="All mirrored locale games")
    ap.add_argument(
        "--mode",
        choices=("2a", "full"),
        default="2a",
        help="2a = assets only; full = all identical files (use with care)",
    )
    ap.add_argument(
        "--apply",
        action="store_true",
        help="Delete files (default is dry-run)",
    )
    args = ap.parse_args()

    slugs = args.slug or []
    if args.all:
        slugs = game_slugs()
    if not slugs:
        ap.error("Specify --slug or --all")

    locales = args.locale or list(LOCALES)
    manifest: dict = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": args.mode,
        "applied": args.apply,
        "entries": [],
    }
    total_bytes = 0
    total_files = 0

    for slug in slugs:
        for loc in locales:
            files = candidates(slug, loc, args.mode)
            for f in files:
                rel_in_slug = f.relative_to(locale_game_path(loc, slug)).as_posix()
                canonical = f"/{slug}/{rel_in_slug}"
                entry = {
                    "locale": loc,
                    "slug": slug,
                    "deleted_rel": rel_in_slug,
                    "canonical_url": canonical,
                }
                manifest["entries"].append(entry)
                total_bytes += f.stat().st_size
                total_files += 1
                if args.apply:
                    rootf = root_game_path(slug) / rel_in_slug
                    if file_hash(f) != file_hash(rootf):
                        raise SystemExit(f"Hash mismatch before delete: {f}")
                    f.unlink()

    action = "Would remove" if not args.apply else "Removed"
    print(f"{action} {total_files} files ({total_bytes / 1024 / 1024:.2f} MB)")
    REPORTS.mkdir(parents=True, exist_ok=True)
    out = REPORTS / "locale-prune-applied.json"
    if args.apply and out.exists():
        prior = json.loads(out.read_text(encoding="utf-8"))
        if isinstance(prior.get("entries"), list):
            manifest["entries"] = prior["entries"] + manifest["entries"]
    out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Manifest: {out}")
    if not args.apply:
        print("Re-run with --apply after review. Then run rewrite-canonical-refs.py")


if __name__ == "__main__":
    main()