from pathlib import Path
import html, json, re
ROOT = Path(__file__).resolve().parents[1]
SITE = "https://2048hub.com"
LOCALES = ("ja", "es", "fr", "it")

def hreflang(slug=None):
    if slug:
        paths = {loc: f"{SITE}/{loc}/guides/{slug}/" for loc in ("en", *LOCALES)}
        paths["en"] = f"{SITE}/guides/{slug}/"
    else:
        paths = {loc: f"{SITE}/{loc}/guides/" for loc in LOCALES}
        paths["en"] = f"{SITE}/guides/"
    lines = [f'  <link rel="alternate" hreflang="{k}" href="{v}">' for k, v in paths.items()]
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{paths["en"]}">')
    return "\n".join(lines)

def en_article(slug, title, desc, paras):
    body = "".join(f'<section class="prose-section"><p>{p}</p></section>' for p in paras)
    return (
        f'<!DOCTYPE html><html lang="en"><head>\n{hreflang(slug)}\n'
        f'<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{html.escape(title)} | 2048 Hub</title>'
        f'<meta name="description" content="{html.escape(desc)}">'
        f'<link rel="canonical" href="{SITE}/guides/{slug}/">'
        f'<link rel="stylesheet" href="../../guides/_shared/article.css">'
        f'<link rel="icon" href="../../favicon.svg"></head><body>'
        f'<nav class="site-nav"><a href="{SITE}/">← 2048 Hub</a></nav><article>'
        f'<header class="article-header"><h1>{html.escape(title)}</h1>'
        f'<p class="deck">{html.escape(desc)}</p></header>{body}'
        f'<footer class="article-footer"><p><a href="{SITE}/guides/">All guides</a> · '
        f'<a href="{SITE}/classic-2048/">Classic 2048</a></p></footer></article></body></html>'
    )

data = [
["how-to-reach-4096-8192","How to Reach 4096 and 8192","Post-2048 corner play and patience.",["Keep your anchor corner; avoid Up unless you can recover.","Merge small tiles to open gaps before building the next 1024 pair.","Practice on Classic 2048 or Remastered with undo while learning."]],
["2048-vs-threes-history","2048 vs Threes! and History","Open-source 2048 in 2014 and how rules differ from Threes!.",["Gabriele Cirulli released 2048 in March 2014 inspired by Threes!.","2048 merges equal powers of two on a 4x4 grid.","Play Classic 2048 on 2048 Hub for the standard experience."]],
["corner-vs-snake-2048","Corner vs Snake in 2048","Two names for keeping your highest tile on one edge.",["Anchor bottom-left or bottom-right and feed merges toward it.","Build a monotonic snake along the edge.","Before each swipe, ask if corner and snake survive the move."]],
["hex-2048-strategy-guide","Hex 2048 Strategy","Six directions need rim anchoring instead of one corner.",["Keep the largest cluster on one rim of the hex board.","Avoid high tiles in the center without merge paths."]],
["couch-2048-guide","Couch 2048 Tips","Drag and stack with column discipline.",["Drop pieces to cascade merges toward one side."]],
["flappy-2048-guide","Flappy 2048 Tips","Balance flying and merging.",["Merge lows when altitude is stable."]],
["cupcakes-2048-guide","2048 Cupcakes Guide","Same 4x4 strategy as Classic.",["Use corner + two directions on Cupcakes editions."]],
["brain-training-number-puzzles","2048, Sudoku, Kakuro Stack","Rotate merge puzzles with logic grids.",["2048 trains planning under RNG; Sudoku and Kakuro train logic."]],
["classroom-brain-breaks-2048","2048 for Classroom Brain Breaks","Short browser sessions between lessons.",["3-8 minute runs; discuss corner strategy after play."]],
["mobile-touch-2048-tips","Mobile 2048 Touch Tips","Open Classic full page; swipe from grid center.",["Portrait helps Down swipes for bottom-corner anchors."]],
["remastered-undo-practice","2048 Remastered and Undo","Use undo to learn, then play Classic.",["Rewind bad Up swipes until habits stick."]],
["meme-theme-2048-variants","Meme and Theme 2048 Variants","Doge, Taylor, Minecraft reskins use Classic rules.",["See the 10 variants guide for true rule changes."]],
["schulte-grid-focus-training","Schulte Grid + 2048 Warmup","Scan-order practice before merges.",["One Schulte 5x5 then one Classic run."]],
]
EXISTING = [("how-to-beat-2048","How to Beat 2048"),("10-2048-variants-2026","10 Best 2048 Variants in 2026")]
entries = EXISTING + [(a, b) for a, b, *_ in data]

def main():
    for slug, title, desc, paras in data:
        p = ROOT / "guides" / slug / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(en_article(slug, title, desc, paras), encoding="utf-8")
    lis = "".join(f'<li><a href="{SITE}/guides/{s}/">{html.escape(t)}</a></li>' for s, t in entries)
    (ROOT / "guides/index.html").write_text(
        f'<!DOCTYPE html><html lang="en"><head>\n{hreflang()}\n<meta charset="utf-8">'
        f'<title>Guides | 2048 Hub</title><link rel="canonical" href="{SITE}/guides/">'
        f'<link rel="stylesheet" href="../guides/_shared/article.css"></head><body>'
        f'<nav><a href="{SITE}/">Home</a></nav><article><h1>2048 guides</h1><ul>{lis}</ul></article></body></html>',
        encoding="utf-8",
    )
    ui = {
        "ja": ("2048攻略ガイド", "2048 Hub に戻る", f"{SITE}/ja/", "英語版"),
        "es": ("Guías de 2048", "Volver a 2048 Hub", f"{SITE}/es/", "English"),
        "fr": ("Guides 2048", "Retour à 2048 Hub", f"{SITE}/fr/", "English"),
        "it": ("Guide 2048", "Torna a 2048 Hub", f"{SITE}/it/", "English"),
    }
    for loc, (h1, back, home, enl) in ui.items():
        litems = []
        for s, t in entries:
            od = ROOT / loc / "guides" / s / "index.html"
            od.parent.mkdir(parents=True, exist_ok=True)
            od.write_text(
                f'<!DOCTYPE html><html lang="{loc}"><head>\n{hreflang(s)}\n<meta charset="utf-8">'
                f'<title>{html.escape(t)}</title><link rel="canonical" href="{SITE}/{loc}/guides/{s}/">'
                f'</head><body><a href="{home}">← {back}</a><article><h1>{html.escape(t)}</h1>'
                f'<p><a href="{SITE}/guides/{s}/">{enl}</a> · <a href="{SITE}/{loc}/classic-2048/">Classic</a></p>'
                f'</article></body></html>',
                encoding="utf-8",
            )
            litems.append(f'<li><a href="{SITE}/{loc}/guides/{s}/">{html.escape(t)}</a></li>')
        (ROOT / loc / "guides/index.html").write_text(
            f'<!DOCTYPE html><html lang="{loc}"><head>\n{hreflang()}\n<meta charset="utf-8">'
            f'<title>{html.escape(h1)}</title><link rel="canonical" href="{SITE}/{loc}/guides/">'
            f'</head><body><a href="{home}">← {back}</a><h1>{h1}</h1><ul>{"".join(litems)}</ul></body></html>',
            encoding="utf-8",
        )
    js = ["// Hub guide articles", "window.hubGuides = ["]
    for s, t in entries:
        js.append(f"    {{ title: {json.dumps(t)}, url: {json.dumps(SITE + '/guides/' + s + '/')} }},")
    js.append("];")
    js.append("window.renderHubGuides = function(container) {")
    js.append("    if (!container || !window.hubGuides || !window.hubGuides.length) return;")
    js.append("    if (container.querySelector('a')) return;")
    js.append("    var parts = ['<a href=\"https://2048hub.com/guides/\">All guides</a>'];")
    js.append("    window.hubGuides.forEach(function(guide) {")
    js.append("        parts.push('<span class=\"hub-guides-sep\" aria-hidden=\"true\"> · </span>');")
    js.append("        parts.push('<a href=\"' + guide.url + '\">' + guide.title + '</a>');")
    js.append("    });")
    js.append("    parts.push('<span class=\"hub-guides-sep\" aria-hidden=\"true\"> · </span><a href=\"https://2048hub.com/about/\">About</a>');")
    js.append("    parts.push('<span class=\"hub-guides-sep\" aria-hidden=\"true\"> · </span><a href=\"https://2048hub.com/privacy/\">Privacy</a>');")
    js.append("    container.innerHTML = parts.join('');")
    js.append("};")
    (ROOT / "guides-config.js").write_text("\n".join(js), encoding="utf-8")
    print("done", len(entries))

if __name__ == "__main__":
    main()