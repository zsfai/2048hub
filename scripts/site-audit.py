#!/usr/bin/env python3
"""Full-site audit: sitemap, hreflang, internal links, llms.txt, meta, SEO wording."""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from hub_lang import (
    FOLDER_LOCALES,
    HUB_HREFLANG_URLS,
    SITE,
    game_hreflang_urls,
    hreflang_attr_urls,
    html_lang,
)

ROOT = Path(__file__).resolve().parents[1]

# Inline constants matching rebuild-sitemap.py.
EN_ONLY_GAMES = {
    "out-of-control-ark",
    "volley-random-unblocked",
    "basket-random-unblocked",
    "basketball-legends-unblocked",
    "boxing-random-unblocked",
    "unblocked-games",
    "monkey-mart",
}
LONGFORM_GUIDES = {"how-to-beat-2048", "10-2048-variants-2026"}
LOCALES = FOLDER_LOCALES
ASSET_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".css",
    ".js",
    ".json",
    ".xml",
    ".txt",
    ".wasm",
    ".mp3",
    ".ogg",
    ".woff",
    ".woff2",
    ".ttf",
    ".map",
}

HREF_RE = re.compile(
    r'<link\s+rel="alternate"\s+hreflang="([^"]+)"\s+href="([^"]+)"\s*/?>',
    re.I,
)
URL_RE = re.compile(r"https://2048hub\.com/[a-zA-Z0-9_./%-]*")
LOC_RE = re.compile(r"<loc>([^<]+)</loc>")
HTML_LANG_RE = re.compile(r"<html[^>]*\slang=[\"']([^\"']+)[\"']", re.I)
CANON_RE = re.compile(r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)["\']', re.I)
META_CONTENT_RE = re.compile(
    r'<meta\s+(?:[^>]*?)(?:name|property)=["\']([^"\']+)["\'][^>]*?content=["\']([^"\']*)["\']'
    r"|<meta\s+(?:[^>]*?)content=[\"']([^\"']*)[\"'][^>]*?(?:name|property)=[\"']([^\"']+)[\"']",
    re.I,
)
COMMENT_SEO_RE = re.compile(r"<!--[^>]*\bSEO\b[^>]*-->", re.I)
GEO_SEO_CLASS_RE = re.compile(r'class=["\'][^"\']*\bgeo-seo\b', re.I)
ROBOTS_RE = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\']([^"\']+)["\']', re.I)


def game_slugs() -> list[str]:
    ja = ROOT / "ja"
    skip = {"guides"}
    return sorted(
        p.name
        for p in ja.iterdir()
        if p.is_dir()
        and p.name not in skip
        and (ROOT / p.name / "index.html").is_file()
    )


def url_to_path(url: str) -> Path | None:
    """Map a https://2048hub.com/... URL to a local file, or None if not under site."""
    if not url.startswith(SITE):
        return None
    path = url[len(SITE) :].split("?", 1)[0].split("#", 1)[0]
    if path in ("", "/"):
        return ROOT / "index.html"
    path = path.lstrip("/")
    candidate = ROOT / path
    if candidate.is_file():
        return candidate
    if path.endswith("/"):
        path = path[:-1]
    # Directory index
    idx = ROOT / path / "index.html"
    if idx.is_file():
        return idx
    # Bare file without extension treated as directory
    if candidate.suffix.lower() in ASSET_SUFFIXES:
        return candidate if candidate.is_file() else None
    # Try as file as-is
    if candidate.is_file():
        return candidate
    return None


def path_exists_for_url(url: str) -> bool:
    p = url_to_path(url.rstrip("/") + ("/" if url.endswith("/") or url == SITE or url == SITE + "/" else ""))
    # Normalize: try both with and without trailing slash semantics
    for attempt in (url, url.rstrip("/") + "/", url.rstrip("/")):
        resolved = url_to_path(attempt)
        if resolved is not None and resolved.is_file():
            return True
        # Assets
        if attempt.startswith(SITE + "/"):
            rel = attempt[len(SITE) + 1 :].split("?", 1)[0]
            f = ROOT / rel
            if f.is_file():
                return True
    return False


def is_page_url(url: str) -> bool:
    """True if URL looks like an HTML page (not an asset)."""
    path = urlparse(url).path
    if not path or path.endswith("/"):
        return True
    suffix = Path(path).suffix.lower()
    if suffix in ASSET_SUFFIXES:
        return False
    if suffix in {".html", ".htm"}:
        return True
    # no suffix → treat as page directory
    return suffix == ""


def collect_hub_html_files() -> list[Path]:
    files: list[Path] = []
    for name in ("index.html",):
        p = ROOT / name
        if p.is_file():
            files.append(p)
    for loc in LOCALES:
        p = ROOT / loc / "index.html"
        if p.is_file():
            files.append(p)
    # guides
    for base in [ROOT / "guides", *(ROOT / loc / "guides" for loc in LOCALES)]:
        if not base.is_dir():
            continue
        idx = base / "index.html"
        if idx.is_file():
            files.append(idx)
        for d in sorted(base.iterdir()):
            if d.is_dir() and (d / "index.html").is_file():
                files.append(d / "index.html")
    # game shell pages only (one level)
    for slug in game_slugs():
        for base in [ROOT, *(ROOT / loc for loc in LOCALES)]:
            p = base / slug / "index.html"
            if p.is_file():
                files.append(p)
    for slug in EN_ONLY_GAMES:
        p = ROOT / slug / "index.html"
        if p.is_file():
            files.append(p)
    for trust in ("about", "privacy"):
        p = ROOT / trust / "index.html"
        if p.is_file():
            files.append(p)
    for folder in ("en", *LOCALES):
        p = (
            ROOT / "parity" / "generator" / "index.html"
            if folder == "en"
            else ROOT / folder / "parity" / "generator" / "index.html"
        )
        if p.is_file():
            files.append(p)
    # dedupe
    seen: set[Path] = set()
    out: list[Path] = []
    for f in files:
        r = f.resolve()
        if r not in seen:
            seen.add(r)
            out.append(f)
    return out


def parse_meta(html: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in META_CONTENT_RE.finditer(html):
        if m.group(1) is not None:
            out[m.group(1).lower()] = m.group(2)
        else:
            out[m.group(4).lower()] = m.group(3)
    return out


def expected_lang_for_file(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    parts = rel.split("/")
    if parts[0] in LOCALES:
        return html_lang(parts[0])
    return "en"


def expected_canonical(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return f"{SITE}/"
    if rel.endswith("/index.html"):
        return f"{SITE}/{rel[: -len('index.html')]}"
    return f"{SITE}/{rel}"


def ascii_letter_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    ascii_letters = sum(1 for c in letters if ord(c) < 128)
    return ascii_letters / len(letters)


def looks_english(text: str) -> bool:
    if not text or len(text) < 40:
        return False
    # High ASCII ratio and common English words
    if ascii_letter_ratio(text) < 0.92:
        return False
    lower = text.lower()
    hits = sum(
        1
        for w in (" the ", " and ", " with ", " your ", " this ", " game ", " puzzle ")
        if w in f" {lower} "
    )
    return hits >= 2


def guide_hreflang_urls(rel: str) -> dict[str, str]:
    return hreflang_attr_urls({
        "en": f"{SITE}/{rel}/",
        **{loc: f"{SITE}/{loc}/{rel}/" for loc in LOCALES},
    })


def actual_hreflang(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    return {m.group(1): m.group(2) for m in HREF_RE.finditer(text)}


def llms_game_slugs() -> set[str]:
    text = (ROOT / "llms.txt").read_text(encoding="utf-8")
    found: set[str] = set()
    for m in re.finditer(r"https://2048hub\.com/([a-z0-9-]+)/", text):
        slug = m.group(1)
        if slug in LOCALES or slug in {"guides", "about", "privacy", "og"}:
            continue
        found.add(slug)
    return found


def issue(priority: str, category: str, message: str, path: str = "") -> dict:
    return {"priority": priority, "category": category, "message": message, "path": path}


def run_audit() -> dict:
    issues: list[dict] = []
    stats: dict = defaultdict(int)

    # --- Sitemap locs ---
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    locs = LOC_RE.findall(sitemap)
    sitemap_404: list[str] = []
    for loc in locs:
        if not path_exists_for_url(loc):
            sitemap_404.append(loc)
            issues.append(
                issue("P0", "sitemap-404", f"Sitemap loc missing on disk: {loc}")
            )
    stats["sitemap_locs"] = len(locs)
    stats["sitemap_404"] = len(sitemap_404)

    # --- Internal links from hub HTML ---
    page_404: list[dict] = []
    asset_missing: list[dict] = []
    for html_path in collect_hub_html_files():
        text = html_path.read_text(encoding="utf-8", errors="replace")
        rel = html_path.relative_to(ROOT).as_posix()
        for url in set(URL_RE.findall(text)):
            url = url.rstrip(".,);\"'")
            if not path_exists_for_url(url):
                entry = {"from": rel, "url": url}
                if is_page_url(url):
                    page_404.append(entry)
                    issues.append(
                        issue(
                            "P0",
                            "internal-404",
                            f"Broken page link {url}",
                            rel,
                        )
                    )
                else:
                    asset_missing.append(entry)
                    issues.append(
                        issue(
                            "P2",
                            "asset-missing",
                            f"Missing asset {url}",
                            rel,
                        )
                    )
    stats["internal_page_404"] = len(page_404)
    stats["asset_missing"] = len(asset_missing)

    # --- Hreflang: localized games ---
    for slug in game_slugs():
        exp = hreflang_attr_urls(game_hreflang_urls(slug))
        for base, code in [(ROOT, "en"), *((ROOT / loc, loc) for loc in LOCALES)]:
            p = base / slug / "index.html"
            if not p.is_file():
                # Missing locale page but hreflang elsewhere may still point here
                if code != "en":
                    issues.append(
                        issue(
                            "P0",
                            "locale-missing",
                            f"Missing locale page for {slug} ({code})",
                            f"{code}/{slug}/index.html" if code != "en" else f"{slug}/index.html",
                        )
                    )
                continue
            got = actual_hreflang(p)
            for lang, url in exp.items():
                if got.get(lang) != url:
                    issues.append(
                        issue(
                            "P0" if path_exists_for_url(url) is False or got.get(lang) != url else "P1",
                            "hreflang",
                            f"hreflang {lang!r}: expected {url!r} got {got.get(lang)!r}",
                            p.relative_to(ROOT).as_posix(),
                        )
                    )
                elif not path_exists_for_url(url):
                    issues.append(
                        issue(
                            "P0",
                            "hreflang-404",
                            f"hreflang {lang} points to missing {url}",
                            p.relative_to(ROOT).as_posix(),
                        )
                    )
            for lang in got:
                if lang not in exp:
                    issues.append(
                        issue(
                            "P1",
                            "hreflang",
                            f"unexpected hreflang {lang!r}",
                            p.relative_to(ROOT).as_posix(),
                        )
                    )

    # --- EN-only games: only en + x-default ---
    for slug in EN_ONLY_GAMES:
        p = ROOT / slug / "index.html"
        if not p.is_file():
            continue
        got = actual_hreflang(p)
        allowed = {"en", "x-default"}
        for lang in got:
            if lang not in allowed:
                issues.append(
                    issue(
                        "P1",
                        "hreflang-en-only",
                        f"EN-only game has hreflang {lang!r}",
                        p.relative_to(ROOT).as_posix(),
                    )
                )
        for lang in allowed:
            if lang not in got:
                issues.append(
                    issue(
                        "P1",
                        "hreflang-en-only",
                        f"EN-only game missing hreflang {lang!r}",
                        p.relative_to(ROOT).as_posix(),
                    )
                )

    # --- Parity level generator (nested, not a top-level game slug) ---
    gen_folder_urls = {
        "en": f"{SITE}/parity/generator/",
        **{loc: f"{SITE}/{loc}/parity/generator/" for loc in LOCALES},
    }
    gen_exp = hreflang_attr_urls(gen_folder_urls)
    for folder in ("en", *LOCALES):
        p = (
            ROOT / "parity" / "generator" / "index.html"
            if folder == "en"
            else ROOT / folder / "parity" / "generator" / "index.html"
        )
        if not p.is_file():
            issues.append(
                issue("P1", "generator", f"Missing Parity generator page ({folder})")
            )
            continue
        got = actual_hreflang(p)
        for lang, url in gen_exp.items():
            if got.get(lang) != url:
                issues.append(
                    issue(
                        "P1",
                        "hreflang-generator",
                        f"generator hreflang {lang!r}: expected {url!r} got {got.get(lang)!r}",
                        p.relative_to(ROOT).as_posix(),
                    )
                )

    # --- Hub home hreflang ---
    hub_exp = hreflang_attr_urls(HUB_HREFLANG_URLS)
    for path, _code in [
        (ROOT / "index.html", "en"),
        *((ROOT / loc / "index.html", loc) for loc in LOCALES),
    ]:
        if not path.is_file():
            continue
        got = actual_hreflang(path)
        for lang, url in hub_exp.items():
            if got.get(lang) != url:
                issues.append(
                    issue(
                        "P1",
                        "hreflang-hub",
                        f"hub hreflang {lang!r}: expected {url!r} got {got.get(lang)!r}",
                        path.relative_to(ROOT).as_posix(),
                    )
                )

    # --- Longform guides hreflang ---
    for slug in LONGFORM_GUIDES:
        rel = f"guides/{slug}"
        exp = guide_hreflang_urls(rel)
        for base in [ROOT, *(ROOT / loc for loc in LOCALES)]:
            p = base / "guides" / slug / "index.html"
            if not p.is_file():
                continue
            robots = ROBOTS_RE.search(p.read_text(encoding="utf-8", errors="replace"))
            if robots and "noindex" in robots.group(1).lower():
                issues.append(
                    issue(
                        "P1",
                        "guide-stub",
                        f"Longform guide unexpectedly noindex",
                        p.relative_to(ROOT).as_posix(),
                    )
                )
            got = actual_hreflang(p)
            for lang, url in exp.items():
                if got.get(lang) != url:
                    issues.append(
                        issue(
                            "P1",
                            "hreflang-guide",
                            f"guide hreflang {lang!r}: expected {url!r} got {got.get(lang)!r}",
                            p.relative_to(ROOT).as_posix(),
                        )
                    )

    # --- Short guide stubs: should be noindex, no 5-lang hreflang ---
    guides_dir = ROOT / "guides"
    if guides_dir.is_dir():
        for d in guides_dir.iterdir():
            if not d.is_dir() or d.name in LONGFORM_GUIDES:
                continue
            for loc in LOCALES:
                p = ROOT / loc / "guides" / d.name / "index.html"
                if not p.is_file():
                    continue
                text = p.read_text(encoding="utf-8", errors="replace")
                robots = ROBOTS_RE.search(text)
                if not robots or "noindex" not in robots.group(1).lower():
                    issues.append(
                        issue(
                            "P1",
                            "guide-stub",
                            "Short guide locale stub missing noindex",
                            p.relative_to(ROOT).as_posix(),
                        )
                    )
                got = actual_hreflang(p)
                for lang in ("ja", "es", "fr", "it"):
                    if lang in got:
                        issues.append(
                            issue(
                                "P1",
                                "guide-stub",
                                f"Stub should not advertise hreflang {lang}",
                                p.relative_to(ROOT).as_posix(),
                            )
                        )

    # --- Canonical / html lang ---
    for html_path in collect_hub_html_files():
        text = html_path.read_text(encoding="utf-8", errors="replace")
        rel = html_path.relative_to(ROOT).as_posix()
        # Skip noindex stubs for canonical (they intentionally point at EN)
        robots = ROBOTS_RE.search(text)
        is_stub = bool(robots and "noindex" in robots.group(1).lower())
        lang_m = HTML_LANG_RE.search(text)
        expected_lang = expected_lang_for_file(html_path)
        if lang_m:
            got_lang = lang_m.group(1)
            if got_lang.lower() != expected_lang.lower() and not is_stub:
                issues.append(
                    issue(
                        "P1",
                        "html-lang",
                        f"html lang={got_lang!r} expected {expected_lang!r}",
                        rel,
                    )
                )
        else:
            issues.append(issue("P2", "html-lang", "missing html lang attribute", rel))
        canon_m = CANON_RE.search(text)
        if canon_m and not is_stub:
            expected = expected_canonical(html_path)
            got = canon_m.group(1)
            if got.rstrip("/") != expected.rstrip("/"):
                issues.append(
                    issue(
                        "P1",
                        "canonical",
                        f"canonical {got!r} expected {expected!r}",
                        rel,
                    )
                )

    # --- Sitemap consistency: expected URLs ---
    expected_urls: set[str] = {f"{SITE}/", *(f"{SITE}/{loc}/" for loc in LOCALES)}
    for slug in game_slugs():
        for url in game_hreflang_urls(slug).values():
            expected_urls.add(url)
    for slug in EN_ONLY_GAMES:
        if (ROOT / slug / "index.html").is_file():
            expected_urls.add(f"{SITE}/{slug}/")
    gen_urls = {
        "en": f"{SITE}/parity/generator/",
        **{loc: f"{SITE}/{loc}/parity/generator/" for loc in LOCALES},
    }
    if all(path_exists_for_url(url) for url in gen_urls.values()):
        expected_urls.update(gen_urls.values())
    for trust in ("about", "privacy"):
        if (ROOT / trust / "index.html").is_file():
            expected_urls.add(f"{SITE}/{trust}/")
    expected_urls.add(f"{SITE}/guides/")
    for loc in LOCALES:
        if (ROOT / loc / "guides" / "index.html").is_file():
            expected_urls.add(f"{SITE}/{loc}/guides/")
    if (ROOT / "guides").is_dir():
        for d in (ROOT / "guides").iterdir():
            if d.is_dir() and (d / "index.html").is_file():
                if d.name in LONGFORM_GUIDES:
                    for url in guide_hreflang_urls(f"guides/{d.name}").values():
                        expected_urls.add(url)
                else:
                    expected_urls.add(f"{SITE}/guides/{d.name}/")

    sitemap_set = set(locs)
    # Only flag expected that exist on disk but missing from sitemap
    for url in sorted(expected_urls - sitemap_set):
        if path_exists_for_url(url):
            issues.append(
                issue("P1", "sitemap-missing", f"On disk but not in sitemap: {url}")
            )
        else:
            # Expected by formula but file missing — covered by locale-missing
            pass
    for url in sorted(sitemap_set - expected_urls):
        # Extra in sitemap (e.g. flower-field locale that shouldn't be listed yet)
        if not path_exists_for_url(url):
            continue  # already P0 sitemap-404
        issues.append(
            issue("P2", "sitemap-extra", f"In sitemap but outside expected set: {url}")
        )

    # --- llms.txt vs games ---
    llms = llms_game_slugs()
    disk_games = set(game_slugs()) | {s for s in EN_ONLY_GAMES if (ROOT / s / "index.html").is_file()}
    for slug in sorted(disk_games - llms):
        issues.append(
            issue("P2", "llms", f"Game on disk missing from llms.txt: {slug}")
        )
    for slug in sorted(llms - disk_games):
        issues.append(
            issue("P2", "llms", f"llms.txt lists unknown/missing game: {slug}")
        )

    # --- SEO wording ---
    for html_path in collect_hub_html_files():
        text = html_path.read_text(encoding="utf-8", errors="replace")
        rel = html_path.relative_to(ROOT).as_posix()
        if COMMENT_SEO_RE.search(text):
            issues.append(
                issue("P2", "seo-wording", "HTML comment contains 'SEO'", rel)
            )
        if GEO_SEO_CLASS_RE.search(text):
            issues.append(
                issue("P2", "seo-wording", "class geo-seo present (prefer game-about)", rel)
            )

    # --- Meta quality: locale pages with English twitter/og ---
    for loc in ("es", "fr", "it", "pt", "de", "tr", "ko"):
        for slug in game_slugs():
            p = ROOT / loc / slug / "index.html"
            if not p.is_file():
                continue
            meta = parse_meta(p.read_text(encoding="utf-8", errors="replace"))
            for key in ("twitter:title", "twitter:description", "og:title", "og:description"):
                val = meta.get(key, "")
                if looks_english(val):
                    issues.append(
                        issue(
                            "P1",
                            "meta-lang",
                            f"{key} looks English on {loc} page: {val[:80]}…",
                            p.relative_to(ROOT).as_posix(),
                        )
                    )

    # --- card-2048 sub-sitemap ---
    for base in [ROOT / "card-2048", *(ROOT / loc / "card-2048" for loc in LOCALES)]:
        robots = base / "robots.txt"
        if robots.is_file():
            rtxt = robots.read_text(encoding="utf-8", errors="replace")
            if "card-2048/sitemap.xml" in rtxt:
                issues.append(
                    issue(
                        "P2",
                        "card-sitemap",
                        "robots.txt points at nested card-2048 sitemap",
                        robots.relative_to(ROOT).as_posix(),
                    )
                )
        sm = base / "sitemap.xml"
        if sm.is_file():
            issues.append(
                issue(
                    "P2",
                    "card-sitemap",
                    "Nested card-2048/sitemap.xml exists (prefer root sitemap only)",
                    sm.relative_to(ROOT).as_posix(),
                )
            )

    # --- Flower Field special ---
    flower = {
        "en_exists": (ROOT / "flower-field" / "index.html").is_file(),
        "ja_exists": (ROOT / "ja" / "flower-field" / "index.html").is_file(),
        "es_exists": (ROOT / "es" / "flower-field" / "index.html").is_file(),
        "fr_exists": (ROOT / "fr" / "flower-field" / "index.html").is_file(),
        "it_exists": (ROOT / "it" / "flower-field" / "index.html").is_file(),
    }

    # Deduplicate identical messages (same category+message+path)
    uniq: list[dict] = []
    seen_keys: set[tuple] = set()
    for it in issues:
        key = (it["priority"], it["category"], it["message"], it["path"])
        if key in seen_keys:
            continue
        seen_keys.add(key)
        uniq.append(it)

    by_pri: dict[str, list] = defaultdict(list)
    for it in uniq:
        by_pri[it["priority"]].append(it)

    return {
        "date": date.today().isoformat(),
        "stats": dict(stats),
        "flower_field": flower,
        "issues": uniq,
        "by_priority": {k: len(v) for k, v in by_pri.items()},
        "counts": {
            "P0": len(by_pri["P0"]),
            "P1": len(by_pri["P1"]),
            "P2": len(by_pri["P2"]),
            "P3": len(by_pri["P3"]),
            "total": len(uniq),
        },
    }


def render_markdown(data: dict) -> str:
    lines = [
        f"# 2048 Hub site audit — {data['date']}",
        "",
        "## Summary",
        "",
        f"| Priority | Count |",
        f"|----------|-------|",
        f"| P0 | {data['counts']['P0']} |",
        f"| P1 | {data['counts']['P1']} |",
        f"| P2 | {data['counts']['P2']} |",
        f"| P3 | {data['counts']['P3']} |",
        f"| **Total** | **{data['counts']['total']}** |",
        "",
        "### Stats",
        "",
    ]
    for k, v in sorted(data["stats"].items()):
        lines.append(f"- `{k}`: {v}")
    lines += ["", "## Flower Field", ""]
    ff = data["flower_field"]
    for k, v in ff.items():
        lines.append(f"- `{k}`: {v}")
    lines += [
        "",
        "### Fix options",
        "",
        "- **A (recommended):** Sync es/fr/it game pages via `sync-locales` + FAQ localization, rebuild sitemap.",
        "- **B:** Narrow hreflang/sitemap to en+ja; point ES/FR/IT guide links at EN (or JA).",
        "",
    ]
    for pri in ("P0", "P1", "P2", "P3"):
        items = [i for i in data["issues"] if i["priority"] == pri]
        lines.append(f"## {pri} ({len(items)})")
        lines.append("")
        if not items:
            lines.append("_None._")
            lines.append("")
            continue
        # Group by category
        by_cat: dict[str, list] = defaultdict(list)
        for i in items:
            by_cat[i["category"]].append(i)
        for cat, group in sorted(by_cat.items()):
            lines.append(f"### {cat} ({len(group)})")
            lines.append("")
            for i in group[:80]:
                loc = f" (`{i['path']}`)" if i["path"] else ""
                lines.append(f"- {i['message']}{loc}")
            if len(group) > 80:
                lines.append(f"- … and {len(group) - 80} more")
            lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append(
        "- Short guides under `/ja|es|fr|it/guides/<slug>/` that are `noindex` stubs pointing at English are **intentional**, not gaps."
    )
    lines.append(
        "- EN-only arcade games should not appear under locale prefixes."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    data = run_audit()
    out_dir = ROOT / "reports"
    out_dir.mkdir(exist_ok=True)
    stamp = data["date"]
    md_path = out_dir / f"site-audit-{stamp}.md"
    json_path = out_dir / f"site-audit-{stamp}.json"
    md_path.write_text(render_markdown(data), encoding="utf-8")
    json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {md_path.relative_to(ROOT)}")
    print(f"wrote {json_path.relative_to(ROOT)}")
    print(
        f"P0={data['counts']['P0']} P1={data['counts']['P1']} "
        f"P2={data['counts']['P2']} P3={data['counts']['P3']} total={data['counts']['total']}"
    )
    return 0 if data["counts"]["P0"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
