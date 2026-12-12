#!/usr/bin/env python3
"""Live crawl of https://2048hub.com for SEO / GEO / broken links → HTML report.

Usage:
  python3.12 scripts/live-site-audit.py
  python3.12 scripts/live-site-audit.py --workers 16 --out reports/live-audit.html
"""
from __future__ import annotations

import argparse
import concurrent.futures
import html as html_lib
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://2048hub.com"
USER_AGENT = "2048hub-live-audit/1.0 (+https://2048hub.com/)"

EXPECTED_HREFLANG = {
    "en",
    "ja",
    "es",
    "fr",
    "it",
    "pt-BR",
    "de",
    "tr",
    "ko",
    "x-default",
}
FOLDER_LOCALES = ("ja", "es", "fr", "it", "pt", "de", "tr", "ko")
HTML_LANG_BY_FOLDER = {
    "en": "en",
    "ja": "ja",
    "es": "es",
    "fr": "fr",
    "it": "it",
    "pt": "pt-br",
    "de": "de",
    "tr": "tr",
    "ko": "ko",
}

LOC_RE = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.I)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
HTML_LANG_RE = re.compile(r"<html[^>]*\slang=[\"']([^\"']+)[\"']", re.I)
CANON_RE = re.compile(
    r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']'
    r"|<link[^>]+href=[\"']([^\"']+)[\"'][^>]+rel=[\"']canonical[\"']",
    re.I,
)
HREF_LANG_RE = re.compile(
    r'<link[^>]+rel=["\']alternate["\'][^>]+hreflang=["\']([^"\']+)["\'][^>]+href=["\']([^"\']+)["\']'
    r"|<link[^>]+hreflang=[\"']([^\"']+)[\"'][^>]+href=[\"']([^\"']+)[\"'][^>]+rel=[\"']alternate[\"']",
    re.I,
)
META_RE = re.compile(
    r"<meta\s+([^>]+)>",
    re.I,
)
ATTR_RE = re.compile(r'([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))')
H1_RE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)
JSONLD_RE = re.compile(
    r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.I | re.S,
)
ROBOTS_META_RE = re.compile(
    r'<meta[^>]+name=["\']robots["\'][^>]+content=["\']([^"\']+)["\']',
    re.I,
)
TAG_STRIP_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")

SKIP_SCHEMES = ("mailto:", "tel:", "javascript:", "data:", "#")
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
    ".xml",
    ".txt",
    ".wasm",
    ".mp3",
    ".ogg",
    ".wav",
    ".webm",
    ".mp4",
    ".woff",
    ".woff2",
    ".ttf",
    ".map",
    ".pdf",
}


@dataclass
class Issue:
    severity: str  # critical | warning | info
    category: str
    page: str
    message: str
    detail: str = ""


@dataclass
class PageResult:
    url: str
    status: int | None = None
    error: str = ""
    title: str = ""
    issues: list[Issue] = field(default_factory=list)
    links_out: int = 0


class LinkExtractor(HTMLParser):
    def __init__(self, base: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base = base
        self.hrefs: list[str] = []
        self.srcs: list[str] = []
        self.imgs_missing_alt: int = 0
        self.img_count: int = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = {k.lower(): (v or "") for k, v in attrs}
        if tag == "a" and "href" in ad:
            self.hrefs.append(urljoin(self.base, ad["href"]))
        elif tag == "link" and "href" in ad:
            self.hrefs.append(urljoin(self.base, ad["href"]))
        elif tag in {"script", "img", "source", "audio", "video", "iframe"} and "src" in ad:
            self.srcs.append(urljoin(self.base, ad["src"]))
        if tag == "img":
            self.img_count += 1
            if "alt" not in ad:
                self.imgs_missing_alt += 1
        if tag == "image" and "href" in ad:  # svg
            self.srcs.append(urljoin(self.base, ad["href"]))


def ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    return ctx


def fetch(
    url: str,
    *,
    method: str = "GET",
    timeout: float = 25.0,
    max_bytes: int | None = 2_500_000,
) -> tuple[int, dict[str, str], bytes, str]:
    req = urllib.request.Request(
        url,
        method=method,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "*/*",
            "Accept-Language": "en,*;q=0.5",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl_context()) as resp:
            status = getattr(resp, "status", None) or resp.getcode()
            headers = {k.lower(): v for k, v in resp.headers.items()}
            raw = resp.read() if method != "HEAD" else b""
            if max_bytes is not None and len(raw) > max_bytes:
                raw = raw[:max_bytes]
            return int(status), headers, raw, ""
    except urllib.error.HTTPError as e:
        body = b""
        try:
            body = e.read(65536)
        except Exception:
            pass
        headers = {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}
        return int(e.code), headers, body, str(e)
    except Exception as e:
        return 0, {}, b"", f"{type(e).__name__}: {e}"


def normalize_url(url: str) -> str:
    url, _frag = urldefrag(url.strip())
    if not url:
        return ""
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return url
    # collapse default ports; keep path
    path = p.path or "/"
    if path != "/" and not path.endswith("/") and Path(path).suffix.lower() not in ASSET_EXT:
        # leave as-is (some assets lack ext)
        pass
    netloc = p.netloc.lower()
    query = f"?{p.query}" if p.query else ""
    return f"{p.scheme}://{netloc}{path}{query}"


def is_internal(url: str) -> bool:
    p = urlparse(url)
    return p.netloc.lower() in {"", "2048hub.com", "www.2048hub.com"}


def to_site_url(url: str) -> str:
    p = urlparse(url)
    if p.netloc.lower() == "www.2048hub.com":
        return f"https://2048hub.com{p.path}{('?' + p.query) if p.query else ''}"
    if not p.netloc:
        return urljoin(SITE + "/", url)
    return url


def looks_like_html_url(url: str) -> bool:
    path = urlparse(url).path
    if not path or path.endswith("/"):
        return True
    suf = Path(path).suffix.lower()
    if suf in ASSET_EXT:
        return False
    return suf in {"", ".html", ".htm"} or suf not in ASSET_EXT


def folder_of(url: str) -> str:
    path = urlparse(url).path.strip("/")
    if not path:
        return "en"
    first = path.split("/", 1)[0]
    if first in FOLDER_LOCALES:
        return first
    return "en"


def parse_meta_attrs(html: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in META_RE.finditer(html):
        attrs = {}
        for am in ATTR_RE.finditer(m.group(1)):
            key = am.group(1).lower()
            val = am.group(3) if am.group(3) is not None else (
                am.group(4) if am.group(4) is not None else am.group(5) or ""
            )
            attrs[key] = val
        name = (attrs.get("name") or attrs.get("property") or "").lower()
        content = attrs.get("content", "")
        if name:
            out[name] = content
    return out


def parse_hreflang(html: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in HREF_LANG_RE.finditer(html):
        if m.group(1) is not None:
            out[m.group(1)] = m.group(2)
        else:
            out[m.group(3)] = m.group(4)
    return out


def clean_text(s: str) -> str:
    s = TAG_STRIP_RE.sub(" ", s)
    return WS_RE.sub(" ", html_lib.unescape(s)).strip()


def ascii_letter_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if ord(c) < 128) / len(letters)


def looks_english(text: str) -> bool:
    if not text or len(text) < 36:
        return False
    if ascii_letter_ratio(text) < 0.9:
        return False
    lower = f" {text.lower()} "
    hits = sum(
        1
        for w in (" the ", " and ", " with ", " your ", " this ", " game ", " puzzle ", " free ")
        if w in lower
    )
    return hits >= 2


def issue(sev: str, cat: str, page: str, message: str, detail: str = "") -> Issue:
    return Issue(sev, cat, page, message, detail)


def analyze_page(url: str, status: int, body: bytes, content_type: str) -> PageResult:
    pr = PageResult(url=url, status=status)
    if status != 200:
        pr.error = f"HTTP {status}"
        pr.issues.append(issue("critical", "page-status", url, f"页面不可访问 HTTP {status}"))
        return pr
    if "html" not in (content_type or "").lower() and not body.lstrip().startswith((b"<!DOCTYPE", b"<html", b"<HTML")):
        # still try if looks like html
        if b"<html" not in body[:2000].lower() and b"<!doctype" not in body[:2000].lower():
            pr.issues.append(
                issue("warning", "content-type", url, f"非 HTML Content-Type: {content_type or 'unknown'}")
            )
            return pr

    try:
        text = body.decode("utf-8", errors="replace")
    except Exception:
        text = body.decode("latin-1", errors="replace")

    title_m = TITLE_RE.search(text)
    title = clean_text(title_m.group(1)) if title_m else ""
    pr.title = title
    meta = parse_meta_attrs(text)
    desc = meta.get("description", "")
    robots = meta.get("robots", "")
    if not robots:
        rm = ROBOTS_META_RE.search(text)
        robots = rm.group(1) if rm else ""
    is_noindex = "noindex" in robots.lower()

    # --- SEO ---
    if not title:
        pr.issues.append(issue("critical", "seo-title", url, "缺少 <title>"))
    else:
        if len(title) < 10:
            pr.issues.append(issue("warning", "seo-title", url, f"标题过短（{len(title)} 字符）", title))
        elif len(title) > 70:
            pr.issues.append(issue("warning", "seo-title", url, f"标题过长（{len(title)} 字符）", title[:120]))
        if title.lower() in {"untitled", "document"}:
            pr.issues.append(issue("critical", "seo-title", url, "标题无效", title))

    if not desc and not is_noindex:
        pr.issues.append(issue("warning", "seo-description", url, "缺少 meta description"))
    elif desc:
        if len(desc) < 40 and not is_noindex:
            pr.issues.append(
                issue("info", "seo-description", url, f"description 偏短（{len(desc)}）", desc[:120])
            )
        elif len(desc) > 170:
            pr.issues.append(
                issue("warning", "seo-description", url, f"description 过长（{len(desc)}）", desc[:160])
            )

    lang_m = HTML_LANG_RE.search(text)
    folder = folder_of(url)
    expected_lang = HTML_LANG_BY_FOLDER.get(folder, "en")
    if not lang_m:
        pr.issues.append(issue("warning", "seo-html-lang", url, "缺少 html lang"))
    else:
        got = lang_m.group(1).lower().replace("_", "-")
        if got != expected_lang and not is_noindex:
            pr.issues.append(
                issue(
                    "warning",
                    "seo-html-lang",
                    url,
                    f"html lang={lang_m.group(1)!r}，期望 {expected_lang!r}",
                )
            )

    canon_m = CANON_RE.search(text)
    if not canon_m and not is_noindex:
        pr.issues.append(issue("warning", "seo-canonical", url, "缺少 canonical"))
    elif canon_m:
        canon = canon_m.group(1) or canon_m.group(2) or ""
        if not is_noindex:
            # self-canonical: strip query for compare
            page_norm = normalize_url(url.split("?")[0])
            canon_norm = normalize_url(canon.split("?")[0])
            if page_norm.rstrip("/") != canon_norm.rstrip("/"):
                # allow trailing slash differences already handled; still flag mismatch
                if urlparse(page_norm).path.rstrip("/") != urlparse(canon_norm).path.rstrip("/"):
                    pr.issues.append(
                        issue(
                            "warning",
                            "seo-canonical",
                            url,
                            "canonical 与当前 URL 不一致",
                            f"canonical={canon}",
                        )
                    )
        if canon.startswith("http://"):
            pr.issues.append(issue("critical", "seo-canonical", url, "canonical 使用 http://"))

    h1s = [clean_text(m.group(1)) for m in H1_RE.finditer(text)]
    # Construct game shells often have no H1 (canvas-only) — downgrade
    is_game_shell = bool(
        re.search(r'content=["\']Construct 3["\']', text, re.I)
        or "scripts/c3runtime.js" in text
        or 'id="fb-root"' in text and "Construct" in text
    )
    if not h1s and not is_noindex and not is_game_shell:
        pr.issues.append(issue("info", "seo-h1", url, "页面无 H1"))
    elif len(h1s) > 1:
        pr.issues.append(
            issue("info", "seo-h1", url, f"多个 H1（{len(h1s)}）", " | ".join(h1s[:3]))
        )

    # Open Graph / Twitter
    if not is_noindex:
        for key in ("og:title", "og:description", "og:url", "og:image"):
            if key not in meta:
                pr.issues.append(issue("info", "seo-og", url, f"缺少 {key}"))
        if "og:url" in meta:
            og = normalize_url(meta["og:url"].split("?")[0])
            if urlparse(og).path.rstrip("/") != urlparse(url).path.rstrip("/"):
                pr.issues.append(
                    issue("warning", "seo-og", url, "og:url 与页面 URL 不一致", meta["og:url"])
                )

    # --- GEO / i18n / AI ---
    hrefs_lang = parse_hreflang(text)
    path = urlparse(url).path
    path_n = path if path.endswith("/") else path + ("/" if path else "/")
    is_hub = path_n in {"/", "/ja/", "/es/", "/fr/", "/it/", "/pt/", "/de/", "/tr/", "/ko/"}
    is_game_or_section = bool(
        re.match(
            r"^/(?:(?:ja|es|fr|it|pt|de|tr|ko)/)?(?:[a-z0-9-]+|guides(?:/[a-z0-9-]+)?|parity/generator)/$",
            path_n,
        )
    )
    skip_hreflang_paths = path_n in {"/about/", "/privacy/"}
    if not is_noindex and not skip_hreflang_paths and (is_hub or is_game_or_section):
        if not hrefs_lang:
            pr.issues.append(issue("warning", "geo-hreflang", url, "缺少 hreflang alternate 链接"))
        else:
            en_only = set(hrefs_lang) <= {"en", "x-default"} and len(hrefs_lang) <= 2
            if "x-default" not in hrefs_lang and not en_only:
                pr.issues.append(issue("warning", "geo-hreflang", url, "缺少 hreflang x-default"))
            missing = EXPECTED_HREFLANG - set(hrefs_lang)
            if len(hrefs_lang) >= 5 and missing:
                pr.issues.append(
                    issue(
                        "warning",
                        "geo-hreflang",
                        url,
                        f"hreflang 不完整，缺少: {', '.join(sorted(missing))}",
                    )
                )
            if "x-default" in hrefs_lang and not hrefs_lang["x-default"].startswith(SITE):
                pr.issues.append(
                    issue(
                        "warning",
                        "geo-hreflang",
                        url,
                        "x-default 未指向本站英文",
                        hrefs_lang["x-default"],
                    )
                )

    # Locale meta should not stay English on non-EN pages
    if folder != "en" and not is_noindex:
        for key in ("og:title", "og:description", "twitter:title", "twitter:description", "description"):
            val = meta.get(key, "")
            if looks_english(val):
                pr.issues.append(
                    issue(
                        "warning",
                        "geo-meta-lang",
                        url,
                        f"{key} 疑似仍为英文",
                        val[:100],
                    )
                )
        if title and looks_english(title) and folder in {"ja", "ko", "tr", "pt", "de", "es", "fr", "it"}:
            # titles often keep brand "2048" — only flag if strongly English phrase-y
            if sum(1 for w in ("free", "online", "play", "game") if w in title.lower()) >= 2:
                pr.issues.append(issue("info", "geo-meta-lang", url, "title 疑似偏英文", title[:100]))

    # JSON-LD for GEO / AI citation
    ld_blocks = JSONLD_RE.findall(text)
    if not ld_blocks and not is_noindex and not is_game_shell:
        pr.issues.append(issue("info", "geo-jsonld", url, "缺少 JSON-LD 结构化数据"))
    else:
        types: list[str] = []
        for block in ld_blocks:
            try:
                data = json.loads(block)
            except json.JSONDecodeError:
                pr.issues.append(issue("warning", "geo-jsonld", url, "JSON-LD 无法解析"))
                continue
            items = data if isinstance(data, list) else [data]
            for item in items:
                if isinstance(item, dict):
                    t = item.get("@type")
                    if isinstance(t, list):
                        types.extend(str(x) for x in t)
                    elif t:
                        types.append(str(t))
        if ld_blocks and not types and not is_game_shell:
            pr.issues.append(issue("info", "geo-jsonld", url, "JSON-LD 未声明 @type"))

    # Images missing alt
    extractor = LinkExtractor(url)
    try:
        extractor.feed(text)
    except Exception:
        pass
    if extractor.imgs_missing_alt and not is_game_shell:
        pr.issues.append(
            issue(
                "info",
                "seo-alt",
                url,
                f"{extractor.imgs_missing_alt}/{extractor.img_count} 张图片缺少 alt",
            )
        )

    # Collect links for later status checks
    all_links = []
    for u in extractor.hrefs + extractor.srcs:
        u = normalize_url(to_site_url(u))
        if not u or u.startswith(SKIP_SCHEMES):
            continue
        if any(u.lower().startswith(s) for s in SKIP_SCHEMES):
            continue
        all_links.append(u)
    pr.links_out = len(set(all_links))
    # stash on object for crawler
    pr._links = list(dict.fromkeys(all_links))  # type: ignore[attr-defined]
    return pr


def check_url_status(url: str) -> tuple[str, int, str]:
    # Prefer HEAD; some hosts disallow → fallback GET
    status, headers, _body, err = fetch(url, method="HEAD", timeout=20)
    if status in (405, 501, 403) or status == 0:
        status2, headers2, _b2, err2 = fetch(url, method="GET", timeout=25, max_bytes=4096)
        if status2:
            return url, status2, err2
        return url, status, err or err2
    # Some CDNs return 200 on HEAD for missing with weirdness — treat 404/410/5xx
    return url, status, err


def render_html(report: dict) -> str:
    generated = report["generated"]
    summary = report["summary"]
    pages = report["pages"]
    issues = report["issues"]
    broken = report["broken_links"]
    special = report["special_files"]

    def esc(s: object) -> str:
        return html_lib.escape("" if s is None else str(s))

    sev_counts = summary["by_severity"]
    cat_rows = "".join(
        f"<tr><td>{esc(k)}</td><td>{v}</td></tr>"
        for k, v in sorted(summary["by_category"].items(), key=lambda x: (-x[1], x[0]))
    )

    issue_rows = []
    for it in issues:
        issue_rows.append(
            "<tr class='sev-{sev}'>"
            f"<td><span class='badge {esc(it['severity'])}'>{esc(it['severity'])}</span></td>"
            f"<td>{esc(it['category'])}</td>"
            f"<td><a href='{esc(it['page'])}' target='_blank' rel='noopener'>{esc(it['page'])}</a></td>"
            f"<td>{esc(it['message'])}</td>"
            f"<td class='detail'>{esc(it.get('detail',''))}</td>"
            "</tr>"
        )
    issues_html = "\n".join(issue_rows) or "<tr><td colspan='5'>无问题</td></tr>"

    broken_rows = []
    for b in broken:
        broken_rows.append(
            "<tr>"
            f"<td>{esc(b['status'])}</td>"
            f"<td><a href='{esc(b['url'])}' target='_blank' rel='noopener'>{esc(b['url'])}</a></td>"
            f"<td>{esc(', '.join(b['from'][:5]))}{'…' if len(b['from'])>5 else ''}</td>"
            f"<td>{esc(b.get('error',''))}</td>"
            "</tr>"
        )
    broken_html = "\n".join(broken_rows) or "<tr><td colspan='4'>未发现死链</td></tr>"

    page_rows = []
    for p in pages:
        n_crit = sum(1 for i in p["issues"] if i["severity"] == "critical")
        n_warn = sum(1 for i in p["issues"] if i["severity"] == "warning")
        n_info = sum(1 for i in p["issues"] if i["severity"] == "info")
        page_rows.append(
            "<tr>"
            f"<td><a href='{esc(p['url'])}' target='_blank' rel='noopener'>{esc(p['url'])}</a></td>"
            f"<td>{esc(p.get('status'))}</td>"
            f"<td>{esc(p.get('title',''))}</td>"
            f"<td>{n_crit}</td><td>{n_warn}</td><td>{n_info}</td>"
            f"<td>{esc(p.get('links_out',0))}</td>"
            "</tr>"
        )
    pages_html = "\n".join(page_rows)

    special_rows = "".join(
        f"<tr><td>{esc(k)}</td><td>{esc(v.get('status'))}</td><td>{esc(v.get('error',''))}</td></tr>"
        for k, v in special.items()
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>2048 Hub 线上 SEO / GEO / 死链审计报告</title>
<style>
:root {{
  --bg: #0f1419;
  --panel: #1a222c;
  --text: #e7ecf1;
  --muted: #93a1b0;
  --line: #2b3642;
  --crit: #ff5c5c;
  --warn: #f0b429;
  --info: #5bb8ff;
  --ok: #3ecf8e;
  --accent: #7aa2ff;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0; font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
  background: radial-gradient(1200px 600px at 10% -10%, #1b2a44, transparent),
              radial-gradient(900px 500px at 100% 0%, #1a332a, transparent), var(--bg);
  color: var(--text); line-height: 1.5;
}}
a {{ color: var(--accent); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
header {{
  padding: 28px 24px 12px; max-width: 1200px; margin: 0 auto;
}}
header h1 {{ margin: 0 0 8px; font-size: 1.6rem; letter-spacing: .2px; }}
header p {{ margin: 4px 0; color: var(--muted); }}
.wrap {{ max-width: 1200px; margin: 0 auto; padding: 0 24px 48px; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit,minmax(140px,1fr)); gap: 12px; margin: 18px 0 28px; }}
.card {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 12px;
  padding: 14px 16px;
}}
.card .n {{ font-size: 1.8rem; font-weight: 700; }}
.card .l {{ color: var(--muted); font-size: .85rem; }}
.card.critical .n {{ color: var(--crit); }}
.card.warning .n {{ color: var(--warn); }}
.card.info .n {{ color: var(--info); }}
.card.ok .n {{ color: var(--ok); }}
section {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 14px;
  padding: 16px 18px; margin-bottom: 18px;
}}
section h2 {{ margin: 0 0 12px; font-size: 1.15rem; }}
.filters {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px; }}
.filters button {{
  background:#243041; color:var(--text); border:1px solid var(--line);
  border-radius:999px; padding:6px 12px; cursor:pointer;
}}
.filters button.active {{ background:#33507a; border-color:#4d74ad; }}
table {{ width:100%; border-collapse: collapse; font-size: .9rem; }}
th, td {{ border-bottom: 1px solid var(--line); padding: 8px 10px; text-align: left; vertical-align: top; }}
th {{ color: var(--muted); font-weight: 600; position: sticky; top: 0; background: var(--panel); }}
.detail {{ color: var(--muted); max-width: 360px; word-break: break-word; }}
.badge {{
  display:inline-block; padding:2px 8px; border-radius:999px; font-size:.75rem; font-weight:600;
  text-transform: uppercase;
}}
.badge.critical {{ background: rgba(255,92,92,.15); color: var(--crit); }}
.badge.warning {{ background: rgba(240,180,41,.15); color: var(--warn); }}
.badge.info {{ background: rgba(91,184,255,.15); color: var(--info); }}
.scroll {{ max-height: 520px; overflow: auto; border: 1px solid var(--line); border-radius: 10px; }}
.note {{ color: var(--muted); font-size: .88rem; }}
footer {{ color: var(--muted); font-size: .85rem; padding: 8px 0 24px; }}
</style>
</head>
<body>
<header>
  <h1>2048 Hub 线上 SEO / GEO / 死链审计</h1>
  <p>目标站点：<a href="{SITE}/" target="_blank" rel="noopener">{SITE}/</a></p>
  <p>生成时间（UTC）：{esc(generated)} · 爬取页面 {esc(summary['pages_crawled'])} · 检查链接 {esc(summary['urls_checked'])} · 耗时 {esc(summary['elapsed_sec'])}s</p>
</header>
<div class="wrap">
  <div class="cards">
    <div class="card critical"><div class="n">{sev_counts.get('critical',0)}</div><div class="l">Critical</div></div>
    <div class="card warning"><div class="n">{sev_counts.get('warning',0)}</div><div class="l">Warning</div></div>
    <div class="card info"><div class="n">{sev_counts.get('info',0)}</div><div class="l">Info</div></div>
    <div class="card ok"><div class="n">{esc(summary['broken_count'])}</div><div class="l">死链 URL</div></div>
    <div class="card"><div class="n">{esc(summary['pages_ok'])}</div><div class="l">页面 HTTP 200</div></div>
  </div>

  <section>
    <h2>检测范围说明</h2>
    <p class="note">基于线上 <code>sitemap.xml</code> 全量 URL，并额外抓取首页外链发现的本站 HTML；对每个页面抽取 <code>a[href]</code> / <code>link[href]</code> / <code>script[src]</code> / <code>img[src]</code> 等资源做状态探测。SEO：title / description / canonical / html lang / H1 / OG。GEO（国际化 + 生成式引擎）：hreflang、locale meta 语种、JSON-LD、llms.txt / robots.txt。</p>
  </section>

  <section>
    <h2>特殊文件</h2>
    <table>
      <thead><tr><th>URL</th><th>Status</th><th>Error</th></tr></thead>
      <tbody>{special_rows}</tbody>
    </table>
  </section>

  <section>
    <h2>按类别汇总</h2>
    <table>
      <thead><tr><th>Category</th><th>Count</th></tr></thead>
      <tbody>{cat_rows or "<tr><td colspan='2'>无</td></tr>"}</tbody>
    </table>
  </section>

  <section>
    <h2>死链 / 错误链接（本站）</h2>
    <div class="scroll">
    <table>
      <thead><tr><th>Status</th><th>URL</th><th>出现于</th><th>Error</th></tr></thead>
      <tbody>{broken_html}</tbody>
    </table>
    </div>
  </section>

  <section>
    <h2>全部问题明细</h2>
    <div class="filters" id="sevFilters">
      <button type="button" data-sev="all" class="active">全部</button>
      <button type="button" data-sev="critical">Critical</button>
      <button type="button" data-sev="warning">Warning</button>
      <button type="button" data-sev="info">Info</button>
    </div>
    <div class="scroll">
    <table id="issuesTable">
      <thead><tr><th>级别</th><th>类别</th><th>页面</th><th>问题</th><th>详情</th></tr></thead>
      <tbody>{issues_html}</tbody>
    </table>
    </div>
  </section>

  <section>
    <h2>已爬取页面</h2>
    <div class="scroll">
    <table>
      <thead><tr><th>URL</th><th>Status</th><th>Title</th><th>Crit</th><th>Warn</th><th>Info</th><th>出站链接数</th></tr></thead>
      <tbody>{pages_html}</tbody>
    </table>
    </div>
  </section>

  <footer>报告由 <code>scripts/live-site-audit.py</code> 生成。Construct 游戏壳页常无 H1 / 部分无 JSON-LD，已按规则降级为 info 或不计。</footer>
</div>
<script>
document.querySelectorAll('#sevFilters button').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('#sevFilters button').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const sev = btn.dataset.sev;
    document.querySelectorAll('#issuesTable tbody tr').forEach(tr => {{
      if (sev === 'all') {{ tr.style.display = ''; return; }}
      tr.style.display = tr.classList.contains('sev-' + sev) ? '' : 'none';
    }});
  }});
}});
</script>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Live SEO/GEO/broken-link audit for 2048hub.com")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument(
        "--out",
        type=Path,
        default=ROOT / "reports" / f"live-site-audit-{datetime.now().strftime('%Y-%m-%d')}.html",
    )
    ap.add_argument("--json", type=Path, default=None, help="Optional JSON sidecar path")
    ap.add_argument("--max-pages", type=int, default=0, help="0 = all sitemap pages")
    args = ap.parse_args()

    t0 = time.time()
    print("Fetching sitemap…", flush=True)
    st, _h, sm_body, sm_err = fetch(f"{SITE}/sitemap.xml")
    if st != 200:
        print(f"FATAL: sitemap.xml HTTP {st} {sm_err}", file=sys.stderr)
        return 2
    locs = [normalize_url(u) for u in LOC_RE.findall(sm_body.decode("utf-8", errors="replace"))]
    locs = [u for u in locs if u.startswith(SITE)]
    seed = list(dict.fromkeys(locs))
    if args.max_pages:
        seed = seed[: args.max_pages]
    print(f"Sitemap URLs: {len(seed)}", flush=True)

    # Special files
    special_files = {
        f"{SITE}/robots.txt": {},
        f"{SITE}/llms.txt": {},
        f"{SITE}/sitemap.xml": {"status": st, "error": sm_err},
    }
    for u in list(special_files):
        if special_files[u]:
            continue
        s, _hh, body, err = fetch(u)
        special_files[u] = {"status": s, "error": err, "bytes": len(body)}
        if u.endswith("llms.txt") and s != 200:
            pass

    page_results: list[PageResult] = []
    link_sources: dict[str, set[str]] = defaultdict(set)
    discovered_pages: set[str] = set(seed)

    def crawl_one(url: str) -> PageResult:
        status, headers, body, err = fetch(url, method="GET", timeout=30)
        ct = headers.get("content-type", "")
        if status != 200:
            pr = PageResult(url=url, status=status, error=err or f"HTTP {status}")
            pr.issues.append(issue("critical", "page-status", url, f"页面不可访问 HTTP {status}", err))
            pr._links = []  # type: ignore[attr-defined]
            return pr
        pr = analyze_page(url, status, body, ct)
        return pr

    print("Crawling pages…", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(crawl_one, u): u for u in seed}
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            pr = fut.result()
            page_results.append(pr)
            done += 1
            if done % 25 == 0 or done == len(seed):
                print(f"  pages {done}/{len(seed)}", flush=True)
            for link in getattr(pr, "_links", []):
                link_sources[link].add(pr.url)
                if (
                    is_internal(link)
                    and looks_like_html_url(link)
                    and link.startswith(SITE)
                    and link not in discovered_pages
                ):
                    # Only add shallow HTML pages discovered from hubs
                    discovered_pages.add(link)

    # Crawl any HTML pages discovered but not in sitemap (cap extras)
    extras = [u for u in discovered_pages if u not in {p.url for p in page_results} and looks_like_html_url(u)]
    extras = extras[:80]
    if extras:
        print(f"Crawling {len(extras)} extra discovered pages…", flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            for pr in ex.map(crawl_one, extras):
                page_results.append(pr)
                for link in getattr(pr, "_links", []):
                    link_sources[link].add(pr.url)

    # Also ensure every page's own URL is tracked
    for pr in page_results:
        link_sources.setdefault(pr.url, set()).add(pr.url)

    # Status-check unique internal links (pages + assets)
    to_check = sorted(
        {
            u
            for u in link_sources
            if is_internal(u) and u.startswith(("http://", "https://")) and "2048hub.com" in urlparse(u).netloc
        }
    )
    # normalize www
    to_check = [to_site_url(u) if "www." in u else u for u in to_check]
    to_check = list(dict.fromkeys(to_check))
    print(f"Checking {len(to_check)} unique internal URLs…", flush=True)

    status_map: dict[str, tuple[int, str]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(check_url_status, u) for u in to_check]
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            url, status, err = fut.result()
            status_map[url] = (status, err)
            done += 1
            if done % 100 == 0 or done == len(futs):
                print(f"  links {done}/{len(futs)}", flush=True)

    broken: list[dict] = []
    for url, (status, err) in sorted(status_map.items(), key=lambda x: (x[1][0] == 200, x[1][0], x[0])):
        if status == 200:
            continue
        # Ignore empty / soft failures carefully
        if status == 0 or status >= 400:
            broken.append(
                {
                    "url": url,
                    "status": status,
                    "error": err,
                    "from": sorted(link_sources.get(url, []))[:20],
                }
            )

    # Attach broken-link issues onto referring pages
    broken_set = {b["url"] for b in broken}
    for pr in page_results:
        for link in getattr(pr, "_links", []):
            link_n = to_site_url(link)
            if link_n in broken_set or link in broken_set:
                st = status_map.get(link_n, status_map.get(link, (0, "")))[0]
                pr.issues.append(
                    issue(
                        "critical",
                        "broken-link",
                        pr.url,
                        f"页面内链接失效 HTTP {st}",
                        link_n,
                    )
                )

    # Special file issues
    all_issues: list[Issue] = []
    for pr in page_results:
        all_issues.extend(pr.issues)

    for u, info in special_files.items():
        if info.get("status") != 200:
            all_issues.append(
                issue(
                    "critical" if u.endswith(("robots.txt", "sitemap.xml")) else "warning",
                    "special-file",
                    u,
                    f"特殊文件不可用 HTTP {info.get('status')}",
                    info.get("error", ""),
                )
            )
        elif u.endswith("llms.txt"):
            all_issues.append(
                issue("info", "geo-llms", u, "llms.txt 可访问（利于 GEO / AI 引用）")
            )

    # Deduplicate issues
    uniq_issues: list[dict] = []
    seen: set[tuple] = set()
    for it in all_issues:
        key = (it.severity, it.category, it.page, it.message, it.detail)
        if key in seen:
            continue
        seen.add(key)
        uniq_issues.append(
            {
                "severity": it.severity,
                "category": it.category,
                "page": it.page,
                "message": it.message,
                "detail": it.detail,
            }
        )

    # Sort: critical, warning, info
    order = {"critical": 0, "warning": 1, "info": 2}
    uniq_issues.sort(key=lambda x: (order.get(x["severity"], 9), x["category"], x["page"], x["message"]))

    by_sev: dict[str, int] = defaultdict(int)
    by_cat: dict[str, int] = defaultdict(int)
    for it in uniq_issues:
        by_sev[it["severity"]] += 1
        by_cat[it["category"]] += 1

    pages_payload = []
    for pr in sorted(page_results, key=lambda p: p.url):
        pages_payload.append(
            {
                "url": pr.url,
                "status": pr.status,
                "title": pr.title,
                "links_out": pr.links_out,
                "error": pr.error,
                "issues": [
                    {
                        "severity": i.severity,
                        "category": i.category,
                        "page": i.page,
                        "message": i.message,
                        "detail": i.detail,
                    }
                    for i in pr.issues
                ],
            }
        )

    elapsed = round(time.time() - t0, 1)
    report = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ"),
        "site": SITE,
        "summary": {
            "pages_crawled": len(page_results),
            "pages_ok": sum(1 for p in page_results if p.status == 200),
            "urls_checked": len(status_map),
            "broken_count": len(broken),
            "elapsed_sec": elapsed,
            "by_severity": dict(by_sev),
            "by_category": dict(by_cat),
            "issue_total": len(uniq_issues),
        },
        "special_files": special_files,
        "broken_links": broken,
        "issues": uniq_issues,
        "pages": pages_payload,
    }

    out = args.out
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_html(report), encoding="utf-8")
    print(f"Wrote {out}", flush=True)

    json_path = args.json
    if json_path is None:
        json_path = out.with_suffix(".json")
    if not json_path.is_absolute():
        json_path = ROOT / json_path
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {json_path}", flush=True)
    print(
        f"Done: pages={len(page_results)} checked={len(status_map)} "
        f"broken={len(broken)} issues={len(uniq_issues)} "
        f"critical={by_sev.get('critical',0)} warning={by_sev.get('warning',0)} info={by_sev.get('info',0)}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
