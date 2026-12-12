#!/usr/bin/env python3
"""HTTP-check asset URLs extracted from pages (local static server required)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse
import json
import re
import ssl
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

from _dedupe_lib import LOCALES, REPORTS, ROOT, game_slugs, locale_game_path

HREF_SRC = re.compile(
    r"""(?:src|href)\s*=\s*(?P<q>["'])(?P<path>[^"']+)(?P=q)""",
    re.IGNORECASE,
)
CSS_URL = re.compile(r"""url\(\s*(?P<q>["']?)(?P<path>[^"')]+)(?P=q)\s*\)""", re.IGNORECASE)

SKIP_SCHEMES = ("http://", "https://", "//", "mailto:", "javascript:", "data:", "#")


def page_url_for(prefix: str, relpath: str) -> str:
    """Directory URL used to resolve relative src/href/url() in this file."""
    parts = relpath.replace("\\", "/").split("/")
    if parts and "." in parts[-1]:
        parts = parts[:-1]
    tail = "/".join(p for p in parts if p)
    base = prefix.rstrip("/")
    return f"{base}/{tail}/" if tail else f"{base}/"


def iter_scan_files(
    slugs: list[str] | None,
    locales: bool,
) -> list[tuple[Path, str]]:
    """Return (file_path, page_url_path) for context."""
    out: list[tuple[Path, str]] = []
    slug_list = slugs or game_slugs()
    for slug in slug_list:
        root_index = ROOT / slug / "index.html"
        if root_index.is_file():
            out.append((root_index, f"/{slug}/"))
        for p in (ROOT / slug).rglob("*.html"):
            if p.is_file():
                rel = p.relative_to(ROOT / slug).as_posix()
                out.append((p, page_url_for(f"/{slug}", rel)))
        for p in (ROOT / slug).rglob("*.css"):
            if p.is_file():
                rel = p.relative_to(ROOT / slug).as_posix()
                out.append((p, page_url_for(f"/{slug}", rel)))
        if locales:
            for loc in LOCALES:
                ldir = locale_game_path(loc, slug)
                if not ldir.is_dir():
                    continue
                idx = ldir / "index.html"
                if idx.is_file():
                    out.append((idx, f"/{loc}/{slug}/"))
                for p in ldir.rglob("*.html"):
                    if p.is_file() and p != idx:
                        rel = p.relative_to(ldir).as_posix()
                        out.append((p, page_url_for(f"/{loc}/{slug}", rel)))
                for p in ldir.rglob("*.css"):
                    if p.is_file():
                        rel = p.relative_to(ldir).as_posix()
                        out.append((p, page_url_for(f"/{loc}/{slug}", rel)))
    # Hub + guides
    for extra in (ROOT / "index.html", ROOT / "guides" / "index.html"):
        if extra.is_file():
            out.append((extra, "/" if extra.name == "index.html" and extra.parent == ROOT else str(extra.relative_to(ROOT))))
    return out


def extract_urls(text: str, page_path: str) -> list[str]:
    urls: list[str] = []
    for m in HREF_SRC.finditer(text):
        p = m.group("path").strip()
        if p.startswith(SKIP_SCHEMES):
            if p.startswith("http://2048hub.com") or p.startswith("https://2048hub.com"):
                p = urlparse(p).path
            else:
                continue
        if p.startswith("/"):
            urls.append(p)
        else:
            base = page_path.rsplit("/", 1)[0] + "/"
            urls.append(urljoin(base, p))
    for m in CSS_URL.finditer(text):
        p = m.group("path").strip()
        if p.startswith(SKIP_SCHEMES):
            continue
        if p.startswith("/"):
            urls.append(p)
        else:
            base = page_path.rsplit("/", 1)[0] + "/"
            urls.append(urljoin(base, p))
    return urls


def check_url(base: str, path: str, ctx: ssl.SSLContext | None) -> tuple[int, str]:
    url = base.rstrip("/") + path
  # normalize double slashes except after scheme
    url = re.sub(r"(?<!:)//+", "/", url)
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=15) as r:
            return r.status, url
    except urllib.error.HTTPError as e:
        if e.code in (403, 405):
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, context=ctx, timeout=15) as r:
                return r.status, url
        return e.code, url
    except Exception as e:
        return -1, f"{url} ({e})"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8765", help="Local site base URL")
    ap.add_argument("--slug", action="append")
    ap.add_argument("--no-locales", action="store_true")
    ap.add_argument("--manifest", type=Path, default=REPORTS / "locale-prune-applied.json")
    ap.add_argument("--include-manifest-canonical", action="store_true", default=True)
    args = ap.parse_args()

    ctx = ssl.create_default_context()
    files = iter_scan_files(args.slug, not args.no_locales)
    seen: set[str] = set()
    failures: list[dict] = []

    for fpath, page_path in files:
        if fpath.suffix.lower() not in {".html", ".css"}:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for raw in extract_urls(text, page_path):
            path = raw.split("?", 1)[0].split("#", 1)[0]
            if not path or path in seen:
                continue
            seen.add(path)
            if not path.startswith("/"):
                continue
            # Skip external domain paths mistakenly parsed
            if path.startswith("//"):
                continue
            status, detail = check_url(args.base, path, ctx)
            if status != 200:
                failures.append(
                    {
                        "path": path,
                        "status": status,
                        "detail": detail,
                        "from": str(fpath.relative_to(ROOT)),
                    }
                )

    if args.include_manifest_canonical and args.manifest.is_file():
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        for e in manifest.get("entries", []):
            path = e.get("canonical_url", "")
            if not path or path in seen:
                continue
            seen.add(path)
            status, detail = check_url(args.base, path, ctx)
            if status != 200:
                failures.append(
                    {"path": path, "status": status, "detail": detail, "from": "manifest"}
                )

    print(f"Checked {len(seen)} unique paths")
    if failures:
        print(f"FAILURES: {len(failures)}")
        for f in failures[:50]:
            print(f"  [{f['status']}] {f['path']} <- {f['from']}")
        raise SystemExit(1)
    print("All checks passed (HTTP 200).")


if __name__ == "__main__":
    main()