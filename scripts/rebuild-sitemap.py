#!/usr/bin/env python3
"""Regenerate sitemap.xml with en/ja/es/fr/it hreflang for hub and all games."""
from __future__ import annotations

from pathlib import Path

from hub_lang import SITE, game_hreflang_urls

ROOT = Path(__file__).resolve().parents[1]
LASTMOD = "2026-12-12T00:00:00+00:00"

# Trust pages: English only.
EN_TRUST_PAGES = ["about", "privacy"]



def guide_hreflang_urls(rel: str) -> dict[str, str]:
    """rel e.g. guides or guides/how-to-beat-2048"""
    return {
        "en": f"{SITE}/{rel}/",
        "ja": f"{SITE}/ja/{rel}/",
        "es": f"{SITE}/es/{rel}/",
        "fr": f"{SITE}/fr/{rel}/",
        "it": f"{SITE}/it/{rel}/",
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
    return (
        f'        <xhtml:link rel="alternate" hreflang="en" href="{urls["en"]}"/>\n'
        f'        <xhtml:link rel="alternate" hreflang="ja" href="{urls["ja"]}"/>\n'
        f'        <xhtml:link rel="alternate" hreflang="es" href="{urls["es"]}"/>\n'
        f'        <xhtml:link rel="alternate" hreflang="fr" href="{urls["fr"]}"/>\n'
        f'        <xhtml:link rel="alternate" hreflang="it" href="{urls["it"]}"/>\n'
        f'        <xhtml:link rel="alternate" hreflang="x-default" href="{urls["en"]}"/>'
    )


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


def main() -> None:
    slugs = game_slugs()
    hub_urls = {
        "en": f"{SITE}/",
        "ja": f"{SITE}/ja/",
        "es": f"{SITE}/es/",
        "fr": f"{SITE}/fr/",
        "it": f"{SITE}/it/",
    }
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for loc, pri, freq in [
        (hub_urls["en"], "1.0", "weekly"),
        (hub_urls["ja"], "0.95", "weekly"),
        (hub_urls["es"], "0.95", "weekly"),
        (hub_urls["fr"], "0.95", "weekly"),
        (hub_urls["it"], "0.95", "weekly"),
    ]:
        parts.append(entry(loc, hub_urls, pri, freq))

    for slug in slugs:
        urls = game_hreflang_urls(slug)
        for loc in urls.values():
            parts.append(entry(loc, urls, "0.9", "monthly"))

    for slug in EN_ONLY_GAMES:
        if (ROOT / slug / "index.html").is_file():
            parts.append(en_only_entry(slug, "0.45", "monthly"))

    for slug in EN_TRUST_PAGES:
        if (ROOT / slug / "index.html").is_file():
            parts.append(en_only_entry(slug, "0.5", "yearly"))

    for path in guide_paths():
        if path == "guides":
            parts.append(en_only_entry("guides", "0.8", "weekly"))
            for loc in ("ja", "es", "fr", "it"):
                if (ROOT / loc / "guides" / "index.html").is_file():
                    parts.append(single_entry(f"{SITE}/{loc}/guides/", "0.72", "weekly"))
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
