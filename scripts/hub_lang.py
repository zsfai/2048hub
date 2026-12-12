#!/usr/bin/env python3
"""Shared hub navigation and hreflang snippets.

Folder codes are URL prefixes. Brazilian Portuguese lives at /pt/ and is
advertised as pt-BR. Other languages use the same code for folder, hreflang,
and html lang.
"""
from __future__ import annotations

SITE = "https://2048hub.com"

# folder, hreflang, html lang, flag, label, path
HUB_LANGS = [
    ("en", "en", "en", "🇺🇸", "EN", "/"),
    ("ja", "ja", "ja", "🇯🇵", "JA", "/ja/"),
    ("es", "es", "es", "🇪🇸", "ES", "/es/"),
    ("fr", "fr", "fr", "🇫🇷", "FR", "/fr/"),
    ("it", "it", "it", "🇮🇹", "IT", "/it/"),
    ("pt", "pt-BR", "pt-BR", "🇧🇷", "PT", "/pt/"),
    ("de", "de", "de", "🇩🇪", "DE", "/de/"),
    ("tr", "tr", "tr", "🇹🇷", "TR", "/tr/"),
    ("ko", "ko", "ko", "🇰🇷", "KO", "/ko/"),
]

FOLDER_LOCALES = tuple(row[0] for row in HUB_LANGS if row[0] != "en")

HUB_HREFLANG_URLS = {
    folder: f"{SITE}{path}" for folder, _hreflang, _html, _flag, _label, path in HUB_LANGS
}


def html_lang(folder: str) -> str:
    for code, _hreflang, lang, *_rest in HUB_LANGS:
        if code == folder:
            return lang
    return folder


def game_hreflang_urls(slug: str) -> dict[str, str]:
    """Folder code -> absolute URL."""
    return {
        "en": f"{SITE}/{slug}/",
        **{folder: f"{SITE}/{folder}/{slug}/" for folder in FOLDER_LOCALES},
    }


def hreflang_attr_urls(folder_urls: dict[str, str]) -> dict[str, str]:
    """hreflang attribute value -> URL, including x-default."""
    out = {
        hreflang: folder_urls[folder]
        for folder, hreflang, *_rest in HUB_LANGS
    }
    out["x-default"] = folder_urls["en"]
    return out


def render_hreflang(folder_urls: dict[str, str], indent: str = "  ") -> str:
    lines = [
        f'{indent}<link rel="alternate" hreflang="{hreflang}" href="{folder_urls[folder]}">'
        for folder, hreflang, *_rest in HUB_LANGS
    ]
    lines.append(
        f'{indent}<link rel="alternate" hreflang="x-default" href="{folder_urls["en"]}">'
    )
    return "\n".join(lines)


def hreflang_xml(folder_urls: dict[str, str]) -> str:
    lines = [
        f'        <xhtml:link rel="alternate" hreflang="{hreflang}" href="{folder_urls[folder]}"/>'
        for folder, hreflang, *_rest in HUB_LANGS
    ]
    lines.append(
        f'        <xhtml:link rel="alternate" hreflang="x-default" href="{folder_urls["en"]}"/>'
    )
    return "\n".join(lines)


def lang_nav(active: str, *, sidebar: bool = False, aria: str = "Language") -> str:
    kind = "sidebar" if sidebar else "header"
    lines = [
        f'            <nav class="lang-switch lang-switch--{kind} lang-switch--multi" aria-label="{aria}">'
    ]
    for folder, hreflang, lang, flag, label, path in HUB_LANGS:
        cls = "lang-switch__option is-active" if folder == active else "lang-switch__option"
        cur = ' aria-current="page"' if folder == active else ""
        lines.append(
            f'                <a href="{SITE}{path}" class="{cls}" hreflang="{hreflang}" lang="{lang}"{cur}>'
            f'<span class="lang-switch__flag" aria-hidden="true">{flag}</span><span>{label}</span></a>'
        )
    lines.append("            </nav>")
    return "\n".join(lines)


def footer_lang(active: str) -> str:
    parts = []
    for folder, hreflang, lang, flag, label, path in HUB_LANGS:
        cls = "lang-switch__option is-active" if folder == active else "lang-switch__option"
        cur = ' aria-current="page"' if folder == active else ""
        parts.append(
            f'<a href="{SITE}{path}" class="{cls}" hreflang="{hreflang}" lang="{lang}"{cur}>'
            f'<span class="lang-switch__flag" aria-hidden="true">{flag}</span><span>{label}</span></a>'
        )
    return "".join(parts)
