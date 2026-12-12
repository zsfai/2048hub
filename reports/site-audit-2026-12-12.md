# 2048 Hub site audit — 2026-12-12

## Summary

| Priority | Count |
|----------|-------|
| P0 | 0 |
| P1 | 0 |
| P2 | 1 |
| P3 | 0 |
| **Total** | **1** |

### Stats

- `asset_missing`: 1
- `internal_page_404`: 0
- `sitemap_404`: 0
- `sitemap_locs`: 186

## Flower Field

- `en_exists`: True
- `ja_exists`: True
- `es_exists`: True
- `fr_exists`: True
- `it_exists`: True

### Fix options

- **A (recommended):** Sync es/fr/it game pages via `sync-locales` + FAQ localization, rebuild sitemap.
- **B:** Narrow hreflang/sitemap to en+ja; point ES/FR/IT guide links at EN (or JA).

## P0 (0)

_None._

## P1 (0)

_None._

## P2 (1)

### asset-missing (1)

- Missing asset https://2048hub.com/ja/parity/images/screenshot.png (`ja/parity/index.html`)

## P3 (0)

_None._

## Notes

- Short guides under `/ja|es|fr|it/guides/<slug>/` that are `noindex` stubs pointing at English are **intentional**, not gaps.
- EN-only arcade games should not appear under locale prefixes.
