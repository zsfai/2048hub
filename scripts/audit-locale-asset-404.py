#!/usr/bin/env python3
"""Find locale game index refs that 404 under slim layout (assets at /{slug}/ only)."""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin, urlparse

from hub_lang import FOLDER_LOCALES

ROOT = Path(__file__).resolve().parents[1]

HREF_SRC = re.compile(
    r"""(?:src|href)\s*=\s*(?P<q>["'])(?P<path>[^"']+)(?P=q)""",
    re.I,
)
CSS_URL = re.compile(r"""url\(\s*(?P<q>["']?)(?P<path>[^"')]+)(?P=q)\s*\)""", re.I)
BASE_RE = re.compile(r'<base\s+href\s*=\s*(?P<q>["\'])(?P<path>[^"\']+)(?P=q)', re.I)
SKIP = ("http://", "https://", "//", "#", "mailto:", "javascript:", "data:")
ASSET_EXT = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".css",
    ".js",
    ".mjs",
    ".json",
    ".wasm",
    ".mp3",
    ".wav",
    ".ogg",
    ".webm",
    ".mp4",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".map",
}


def page_url(loc: str, slug: str) -> str:
    return f"https://2048hub.com/{loc}/{slug}/"


def resolve(page: str, base: str | None, raw: str) -> str | None:
    raw = raw.strip()
    if not raw or raw.startswith(SKIP) or raw.startswith("?"):
        return None
    if base:
        absu = urljoin(base if base.endswith("/") else base + "/", raw)
    else:
        absu = urljoin(page, raw)
    p = urlparse(absu).path
    return p or None


def disk_ok(url_path: str) -> bool:
    """Map /slug/foo -> ROOT/slug/foo; /hub-x.js -> ROOT/hub-x.js"""
    if not url_path.startswith("/"):
        return False
    rel = url_path.lstrip("/")
    if not rel:
        return True
    # directory indexes
    if rel.endswith("/"):
        return (ROOT / rel / "index.html").is_file() or (ROOT / rel.rstrip("/")).is_dir()
    path = ROOT / rel
    if path.is_file():
        return True
    # try as directory
    if path.is_dir() and (path / "index.html").is_file():
        return True
    return False


def is_assetish(path: str) -> bool:
    lower = path.lower().split("?")[0]
    if any(lower.endswith(ext) for ext in ASSET_EXT):
        return True
    # bare script names without extension rare
    return False


def iter_indexes():
    for loc in FOLDER_LOCALES:
        lroot = ROOT / loc
        if not lroot.is_dir():
            continue
        for idx in sorted(lroot.rglob("index.html")):
            if idx.parent == lroot or idx.parent.name == "guides":
                continue
            rel = idx.relative_to(lroot)
            if len(rel.parts) < 2:
                continue
            slug = rel.parts[0]
            if slug == "parity" and "generator" in rel.parts:
                continue
            yield idx, loc, slug


def main() -> None:
    missing: list[tuple[str, str, str]] = []
    ok_n = 0
    for idx, loc, slug in iter_indexes():
        text = idx.read_text(encoding="utf-8", errors="replace")
        page = page_url(loc, slug)
        bm = BASE_RE.search(text)
        base = None
        if bm:
            b = bm.group("path")
            if b.startswith("/"):
                base = f"https://2048hub.com{b}"
            else:
                base = urljoin(page, b)
        for m in HREF_SRC.finditer(text):
            path = resolve(page, base, m.group("path"))
            if not path or not is_assetish(path):
                continue
            if disk_ok(path):
                ok_n += 1
            else:
                missing.append((str(idx.relative_to(ROOT)), m.group("path"), path))
        # also scan linked css under /{slug}/ for url() if absolute path known
        for m in HREF_SRC.finditer(text):
            raw = m.group("path")
            path = resolve(page, base, raw)
            if not path or not path.endswith(".css"):
                continue
            css_file = ROOT / path.lstrip("/")
            if not css_file.is_file():
                continue
            css = css_file.read_text(encoding="utf-8", errors="replace")
            css_page = f"https://2048hub.com{path.rsplit('/', 1)[0]}/"
            for um in CSS_URL.finditer(css):
                up = resolve(css_page, None, um.group("path"))
                if not up or not is_assetish(up):
                    continue
                if disk_ok(up):
                    ok_n += 1
                else:
                    missing.append(
                        (str(css_file.relative_to(ROOT)), um.group("path"), up)
                    )

    by_slug: dict[str, set[str]] = defaultdict(set)
    by_file: dict[str, list] = defaultdict(list)
    for f, raw, path in missing:
        parts = path.strip("/").split("/")
        slug = parts[0] if parts else "?"
        by_slug[slug].add(path)
        by_file[f].append((raw, path))

    print(f"OK asset hits: {ok_n}")
    print(f"MISSING: {len(missing)} refs ({len(by_slug)} slugs, {len(by_file)} files)")
    print("\n== By game slug (unique missing paths) ==")
    for slug in sorted(by_slug, key=lambda s: (-len(by_slug[s]), s)):
        paths = sorted(by_slug[slug])
        print(f"\n[{slug}] {len(paths)} missing")
        for p in paths[:12]:
            print(f"  {p}")
        if len(paths) > 12:
            print(f"  ... +{len(paths) - 12} more")

    out = ROOT / "reports" / "locale-asset-404.txt"
    out.parent.mkdir(exist_ok=True)
    lines = [f"{f}\t{raw}\t{path}" for f, raw, path in missing]
    out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    print(f"\nFull list: {out}")


if __name__ == "__main__":
    main()