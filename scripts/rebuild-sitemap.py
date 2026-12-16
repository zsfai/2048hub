#!/usr/bin/env python3
"""Regenerate sitemap.xml with en/ja/es/fr/it hreflang for hub and all games."""
from __future__ import annotations

from pathlib import Path

from hub_lang import FOLDER_LOCALES, HUB_HREFLANG_URLS, SITE, game_hreflang_urls, hreflang_xml

ROOT = Path(__file__).resolve().parents[1]
LASTMOD = "2026-12-12T00:00:00+00:00"

# Trust pages: English only.
EN_TRUST_PAGES = ["about", "privacy"]



def guide_hreflang_urls(rel: str) -> dict[str, str]:
    """rel e.g. guides/how-to-beat-2048. Folder code -> URL."""
    return {
        "en": f"{SITE}/{rel}/",
        **{loc: f"{SITE}/{loc}/{rel}/" for loc in FOLDER_LOCALES},
    }


def guide_paths() -> list[str]:
    out = []
    if (ROOT / "guides" / "index.html").is_file():
        out.append("guides")
    for d in sorted((ROOT / "guides").iterdir()):
        if d.is_dir() and (d / "index.html").is_file():
            out.append(f"guides/{d.name}")
    return out

def game_slugs() -> list[str]:
    ja = ROOT / "ja"
    skip = {"guides"}
    return sorted(
        p.name
        for p in ja.iterdir()
        if p.is_dir() and p.name not in skip and (ROOT / p.name / "index.html").is_file()
    )


def hreflang(urls: dict[str, str]) -> str:
    return hreflang_xml(urls)


def entry(loc: str, urls: dict[str, str], priority: str, changefreq: str) -> str:
    return f"""    <url>
        <loc>{loc}</loc>
{hreflang(urls)}
        <lastmod>{LASTMOD}</lastmod>
        <changefreq>{changefreq}</changefreq>
        <priority>{priority}</priority>
    </url>"""


def en_only_entry(path: str, priority: str, changefreq: str) -> str:
    loc = f"{SITE}/{path.strip('/')}/"
    return f"""    <url>
        <loc>{loc}</loc>
        <xhtml:link rel="alternate" hreflang="en" href="{loc}"/>
        <xhtml:link rel="alternate" hreflang="x-default" href="{loc}"/>
        <lastmod>{LASTMOD}</lastmod>
        <changefreq>{changefreq}</changefreq>
        <priority>{priority}</priority>
    </url>"""


def single_entry(loc: str, priority: str, changefreq: str) -> str:
    return f"""    <url>
        <loc>{loc}</loc>
        <lastmod>{LASTMOD}</lastmod>
        <changefreq>{changefreq}</changefreq>
        <priority>{priority}</priority>
    </url>"""


# Locale HTML exists and is a real translation (not a noindex stub).
LONGFORM_GUIDES = {
    "how-to-beat-2048",
    "10-2048-variants-2026",
}

# English-only games: do not invent ja/es/fr/it alternates.
EN_ONLY_GAMES = [
    "out-of-control-ark",
    "volley-random-unblocked",
    "basket-random-unblocked",
    "basketball-legends-unblocked",
    "boxing-random-unblocked",
    "monkey-mart",
]

# English hub pages that are not locale game folders.
EN_HUB_PAGES = [
    "unblocked-games",
]


def main() -> None:
    slugs = game_slugs()
    hub_urls = dict(HUB_HREFLANG_URLS)
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for folder, loc in hub_urls.items():
        pri = "1.0" if folder == "en" else "0.95"
        parts.append(entry(loc, hub_urls, pri, "weekly"))

    for slug in slugs:
        urls = game_hreflang_urls(slug)
        for loc in urls.values():
            parts.append(entry(loc, urls, "0.9", "monthly"))

    gen_urls = {
        "en": f"{SITE}/parity/generator/",
        **{loc: f"{SITE}/{loc}/parity/generator/" for loc in FOLDER_LOCALES},
    }
    if all(
        (
            ROOT / "parity" / "generator" / "index.html"
            if folder == "en"
            else ROOT / folder / "parity" / "generator" / "index.html"
        ).is_file()
        for folder in ("en", *FOLDER_LOCALES)
    ):
        for loc in gen_urls.values():
            parts.append(entry(loc, gen_urls, "0.4", "yearly"))

    for slug in EN_ONLY_GAMES:
        if (ROOT / slug / "index.html").is_file():
            parts.append(en_only_entry(slug, "0.45", "monthly"))

    for slug in EN_HUB_PAGES:
        if (ROOT / slug / "index.html").is_file():
            parts.append(en_only_entry(slug, "0.7", "weekly"))

    for slug in EN_TRUST_PAGES:
        if (ROOT / slug / "index.html").is_file():
            parts.append(en_only_entry(slug, "0.5", "yearly"))

    for path in guide_paths():
        if path == "guides":
            urls = {
                "en": f"{SITE}/guides/",
                **{
                    loc: f"{SITE}/{loc}/guides/"
                    for loc in FOLDER_LOCALES
                    if (ROOT / loc / "guides" / "index.html").is_file()
                },
            }
            for folder, loc in urls.items():
                pri = "0.8" if folder == "en" else "0.72"
                parts.append(entry(loc, urls, pri, "weekly"))
            continue
        slug = path.split("/", 1)[1]
        if slug in LONGFORM_GUIDES:
            urls = guide_hreflang_urls(path)
            for loc in urls.values():
                parts.append(entry(loc, urls, "0.78", "monthly"))
        else:
            parts.append(en_only_entry(path, "0.66", "monthly"))

    parts.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(parts) + "\n", encoding="utf-8")
    n = len([p for p in parts if p.lstrip().startswith("<url>")])
    print(f"wrote {n} urls to sitemap.xml")


if __name__ == "__main__":
    main()
