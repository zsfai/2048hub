#!/usr/bin/env python3
"""Audit byte-identical duplicates in the deploy file set."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse
import json
from collections import defaultdict
from pathlib import Path

from _dedupe_lib import (
    REPORTS,
    LOCALES,
    file_hash,
    game_slugs,
    is_asset_relpath,
    load_pack,
    locale_game_path,
    root_game_path,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-bytes", type=int, default=10240)
    ap.add_argument("--write", action="store_true", help="Write reports/*.json")
    args = ap.parse_args()

    pack = load_pack()
    by_hash: dict[str, list[str]] = defaultdict(list)
    sizes: dict[str, int] = {}

    for path, rel in pack.iter_files():
        st = path.stat()
        sizes[rel.as_posix()] = st.st_size
        if st.st_size < args.min_bytes:
            continue
        by_hash[file_hash(path)].append(rel.as_posix())

    dup_groups = []
    total_waste = 0
    for h, paths in by_hash.items():
        if len(paths) < 2:
            continue
        sz = sizes[paths[0]]
        waste = sz * (len(paths) - 1)
        total_waste += waste
        dup_groups.append(
            {
                "sha256": h,
                "size_bytes": sz,
                "waste_bytes": waste,
                "paths": sorted(paths),
            }
        )
    dup_groups.sort(key=lambda g: -g["waste_bytes"])

    print(f"Duplicate groups (>={args.min_bytes} B): {len(dup_groups)}")
    print(f"Estimated wasted bytes in deploy set: {total_waste / 1024 / 1024:.2f} MB")

    prune_by_slug: dict[str, dict] = {}
    for slug in game_slugs():
        root = root_game_path(slug)
        if not root.is_dir():
            continue
        per_locale = {}
        for loc in LOCALES:
            ldir = locale_game_path(loc, slug)
            if not ldir.is_dir():
                continue
            prune_assets = []
            prune_all_ident = []
            keep = []
            for f in sorted(ldir.rglob("*")):
                if not f.is_file() or f.name == "index.html":
                    continue
                rel = f.relative_to(ldir).as_posix()
                rootf = root / rel
                if not rootf.is_file():
                    keep.append(rel)
                    continue
                if file_hash(f) != file_hash(rootf):
                    keep.append(rel)
                    continue
                prune_all_ident.append(rel)
                if is_asset_relpath(rel):
                    prune_assets.append(rel)
            per_locale[loc] = {
                "prune_assets_2a": prune_assets,
                "prune_all_identical": prune_all_ident,
                "keep_mismatch_or_root_only": keep,
            }
        if per_locale:
            prune_by_slug[slug] = per_locale

    if args.write:
        REPORTS.mkdir(parents=True, exist_ok=True)
        summary_path = REPORTS / "dedupe-summary.json"
        summary_path.write_text(
            json.dumps(
                {
                    "duplicate_groups": len(dup_groups),
                    "waste_bytes": total_waste,
                    "top_groups": dup_groups[:100],
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        for slug, data in prune_by_slug.items():
            (REPORTS / f"locale-prune-{slug}.json").write_text(
                json.dumps(data, indent=2), encoding="utf-8"
            )
        print(f"Wrote {summary_path} and {len(prune_by_slug)} locale-prune-*.json")


if __name__ == "__main__":
    main()