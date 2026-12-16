#!/usr/bin/env python3
"""Build es/, fr/, it/ hub pages and refresh 5-language nav on all hub indexes."""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

from hub_guide_i18n import apply_hub_guide
from hub_lang import (
    FOLDER_LOCALES,
    HUB_HREFLANG_URLS,
    SITE,
    footer_lang,
    lang_nav,
    render_hreflang,
)
from locale_wave2 import HUB_META, SCRIPT_REPL as SCRIPT_REPL_WAVE

ROOT = Path(__file__).resolve().parents[1]
LOCALE_EXCLUDE = "(?:" + "|".join(FOLDER_LOCALES) + ")"
# These pages stay on the English root. Locale hubs must not invent /{loc}/{slug}/.
EN_ONLY_GAMES = (
    "out-of-control-ark",
    "volley-random-unblocked",
    "basket-random-unblocked",
    "basketball-legends-unblocked",
    "boxing-random-unblocked",
    "unblocked-games",
    "monkey-mart",
)


def keep_english_game_urls(text: str, locale: str) -> str:
    for slug in EN_ONLY_GAMES:
        text = text.replace(f"{SITE}/{locale}/{slug}/", f"{SITE}/{slug}/")
    return text

META = {
    "es": {
        "lang": "es",
        "path": "/es/",
        "aria": "Idioma",
        "title": "2048 Hub - Juega 2048 gratis en línea",
        "desc": "Juega variantes populares de 2048 gratis en 2048 Hub: cupcakes, hex, clásico y más. Sin descargas, en el navegador.",
        "og_title": "2048 Hub - Colección de juegos 2048 gratis",
        "og_desc": "Juegos 2048 populares gratis en línea. Sin descargas.",
        "tagline": "Juega 2048 en línea",
        "menu": "Elige un juego",
        "home": "Inicio",
        "welcome_h2": "Colección de juegos 2048",
        "welcome_p": "Elige tu variante favorita de 2048 y juega al instante",
        "feat1": "Juego instantáneo",
        "feat2": "Muchas variantes",
        "feat3": "Multiplataforma",
        "guide_h2": "Guía y consejos 2048",
        "guide_p": "Todo lo que necesitas saber sobre el 2048",
        "faq1": "¿Cómo ganar en 2048?",
        "quick": "Acceso rápido",
        "footer1": "© 2048 Hub - Todos los derechos reservados.",
        "footer2": "¡Los mejores puzzles gratis en línea!",
        "guide_footer": "¿Listo para practicar? <strong>¡Elige un juego en el menú y empieza!</strong>",
        "friend_label": "Enlaces:",
        "friend_aria": "Enlaces",
        "list_puzzles": "2048 y puzles numéricos en 2048 Hub",
        "list_arcade": "Otros arcade en 2048 Hub",
    },
    "fr": {
        "lang": "fr",
        "path": "/fr/",
        "aria": "Langue",
        "title": "2048 Hub - Jouez au 2048 gratuit en ligne",
        "desc": "Jouez aux variantes 2048 populaires gratuitement sur 2048 Hub : cupcakes, hex, classique et plus. Sans téléchargement.",
        "og_title": "2048 Hub - Collection de jeux 2048 gratuits",
        "og_desc": "Jeux 2048 populaires gratuits en ligne. Sans téléchargement.",
        "tagline": "Jouez au 2048 en ligne",
        "menu": "Choisir un jeu",
        "home": "Accueil",
        "welcome_h2": "Collection de jeux 2048",
        "welcome_p": "Choisissez votre variante 2048 préférée et jouez tout de suite",
        "feat1": "Jeu instantané",
        "feat2": "Nombreuses variantes",
        "feat3": "Multiplateforme",
        "guide_h2": "Guide et astuces 2048",
        "guide_p": "Tout savoir sur le jeu 2048",
        "faq1": "Comment gagner au 2048 ?",
        "quick": "Accès rapide",
        "footer1": "© 2048 Hub - Tous droits réservés.",
        "footer2": "Les meilleurs puzzles gratuits en ligne !",
        "guide_footer": "Prêt à vous entraîner ? <strong>Choisissez un jeu dans le menu !</strong>",
        "friend_label": "Liens amis:",
        "friend_aria": "Liens amis",
        "list_puzzles": "2048 et puzzles numériques sur 2048 Hub",
        "list_arcade": "Autres jeux d’arcade sur 2048 Hub",
    },
    "it": {
        "lang": "it",
        "path": "/it/",
        "aria": "Lingua",
        "title": "2048 Hub - Gioca a 2048 gratis online",
        "desc": "Gioca alle varianti 2048 più popolari gratis su 2048 Hub: cupcakes, hex, classico e altro. Nessun download.",
        "og_title": "2048 Hub - Collezione giochi 2048 gratis",
        "og_desc": "Giochi 2048 popolari gratis online. Nessun download.",
        "tagline": "Gioca a 2048 online",
        "menu": "Scegli un gioco",
        "home": "Inizio",
        "welcome_h2": "Collezione giochi 2048",
        "welcome_p": "Scegli la tua variante 2048 preferita e gioca subito",
        "feat1": "Gioco istantaneo",
        "feat2": "Molte varianti",
        "feat3": "Multipiattaforma",
        "guide_h2": "Guida e consigli 2048",
        "guide_p": "Tutto quello che serve sapere sul 2048",
        "faq1": "Come vincere a 2048?",
        "quick": "Accesso rapido",
        "footer1": "© 2048 Hub - Tutti i diritti riservati.",
        "footer2": "I migliori puzzle gratis online!",
        "guide_footer": "Pronto a giocare? <strong>Scegli un gioco dal menu!</strong>",
        "friend_label": "Link amici:",
        "friend_aria": "Link amici",
        "list_puzzles": "2048 e puzzle numerici su 2048 Hub",
        "list_arcade": "Altri arcade su 2048 Hub",
    },
}
META.update(HUB_META)

SCRIPT_REPL = {
    "es": [
        ("title: 'Classic 2048'", "title: '2048 Clásico'"),
        ("description: 'Original 2048 game, simple and easy to learn for beginners'",
         "description: 'El 2048 original, fácil para principiantes'"),
        ("description: 'Classic 2048 game with adorable cupcake theme, perfect for all ages'",
         "description: '2048 con cupcakes adorables'"),
        ("title: '2048 Cupcakes Christmas'", "title: '2048 Cupcakes Navidad'"),
        ("description: '2048 Cupcakes Christmas game with Christmas theme, perfect for all ages'",
         "description: 'Cupcakes navideños en 2048'"),
        ("description: 'Merge tiles to reveal Disney princesses in a rose pink theme'",
         "description: 'Fusiona fichas y descubre princesas Disney'"),
        ("description: 'Merge cats by nobility from alley kitten to Royal Cat'",
         "description: 'Gatos por nobleza hasta el Gato Real'"),
        ("description: 'Combine Minecraft blocks in this themed 2048 game to reach 2048'",
         "description: 'Bloques Minecraft hasta 2048'"),
        ("description: 'Couch 2048 game with couch theme, perfect for all ages'",
         "description: '2048 relajado con piezas arrastrables'"),
        ("description: 'Card 2048 game with card numbers, perfect for all ages'",
         "description: '2048 con cartas de póker'"),
        ("description: '2048 Cars Game with BYD Cars theme, perfect for all ages'",
         "description: 'Coches BYD en 2048'"),
        ("description: 'Flappy Bird meets 2048—fly through pipes while merging numbered tiles'",
         "description: 'Flappy Bird y 2048 juntos'"),
        ("description: 'Doge 2048 game with Doge meme tiles, perfect for all ages'",
         "description: 'Memes Doge en 2048'"),
        ("description: '2048 Remastered game with 2048 theme, perfect for all ages'",
         "description: '2048 remasterizado con mejor gráfica'"),
        ("description: 'Hexagonal grid 2048 variant with more strategic gameplay'",
         "description: '2048 en cuadrícula hexagonal'"),
        ("'<span class=\"new-badge\">NEW</span>'", "'<span class=\"new-badge\">NUEVO</span>'"),
        ('id="backBtn">Home</button>', 'id="backBtn">Inicio</button>'),
        (
            "description: 'Taylor Swift 2048 game with Taylor Swift theme, perfect for all ages'",
            "description: '2048 temático de Taylor Swift, para todas las edades'",
        ),
    ],
    "fr": [
        ("title: 'Classic 2048'", "title: '2048 Classique'"),
        ("description: 'Original 2048 game, simple and easy to learn for beginners'",
         "description: 'Le 2048 original, facile pour débutants'"),
        ("title: '2048 Cupcakes Christmas'", "title: '2048 Cupcakes Noël'"),
        ("description: '2048 Cupcakes Christmas game with Christmas theme, perfect for all ages'",
         "description: 'Cupcakes de Noël en 2048'"),
        ("description: 'Merge tiles to reveal Disney princesses in a rose pink theme'",
         "description: 'Fusionnez pour révéler les princesses Disney'"),
        ("description: 'Merge cats by nobility from alley kitten to Royal Cat'",
         "description: 'Chats par noblesse jusqu\\'au Chat Royal'"),
        ("description: 'Chats par noblesse jusqu au Chat Royal'",
         "description: 'Chats par noblesse jusqu\\'au Chat Royal'"),
        ("description: 'Combine Minecraft blocks in this themed 2048 game to reach 2048'",
         "description: 'Blocs Minecraft jusqu a 2048'"),
        ("description: 'Couch 2048 game with couch theme, perfect for all ages'",
         "description: '2048 relaxant par glisser-déposer'"),
        ("description: 'Card 2048 game with card numbers, perfect for all ages'",
         "description: '2048 avec cartes à jouer'"),
        ("description: '2048 Cars Game with BYD Cars theme, perfect for all ages'",
         "description: 'Voitures BYD en 2048'"),
        ("description: 'Flappy Bird meets 2048—fly through pipes while merging numbered tiles'",
         "description: 'Flappy Bird rencontre 2048'"),
        ("description: 'Doge 2048 game with Doge meme tiles, perfect for all ages'",
         "description: 'Mèmes Doge en 2048'"),
        ("description: '2048 Remastered game with 2048 theme, perfect for all ages'",
         "description: '2048 remasterisé, meilleurs graphismes'"),
        ("description: 'Hexagonal grid 2048 variant with more strategic gameplay'",
         "description: '2048 sur grille hexagonale'"),
        ("'<span class=\"new-badge\">NEW</span>'", "'<span class=\"new-badge\">NOUVEAU</span>'"),
        ('id="backBtn">Home</button>', 'id="backBtn">Accueil</button>'),
        (
            "description: 'Taylor Swift 2048 game with Taylor Swift theme, perfect for all ages'",
            "description: '2048 thème Taylor Swift, pour tous les âges'",
        ),
        (
            "description: 'Classic 2048 game with adorable cupcake theme, perfect for all ages'",
            "description: '2048 cupcakes adorables'",
        ),
    ],
    "it": [
        ("title: 'Classic 2048'", "title: '2048 Classico'"),
        ("description: 'Original 2048 game, simple and easy to learn for beginners'",
         "description: 'Il 2048 originale, facile per principianti'"),
        ("description: 'Classic 2048 game with adorable cupcake theme, perfect for all ages'",
         "description: '2048 con cupcakes adorabili'"),
        ("title: '2048 Cupcakes Christmas'", "title: '2048 Cupcakes Natale'"),
        ("description: '2048 Cupcakes Christmas game with Christmas theme, perfect for all ages'",
         "description: 'Cupcakes natalizi in 2048'"),
        ("description: 'Merge tiles to reveal Disney princesses in a rose pink theme'",
         "description: 'Unisci e scopri le principesse Disney'"),
        ("description: 'Merge cats by nobility from alley kitten to Royal Cat'",
         "description: 'Gatti per nobiltà fino al Gatto Reale'"),
        ("description: 'Gatti per nobilta fino al Gatto Reale'",
         "description: 'Gatti per nobilità fino al Gatto Reale'"),
        ("description: 'Combine Minecraft blocks in this themed 2048 game to reach 2048'",
         "description: 'Blocchi Minecraft fino al 2048'"),
        ("description: 'Couch 2048 game with couch theme, perfect for all ages'",
         "description: '2048 rilassante con tessere trascinabili'"),
        ("description: 'Card 2048 game with card numbers, perfect for all ages'",
         "description: '2048 con carte da gioco'"),
        ("description: '2048 Cars Game with BYD Cars theme, perfect for all ages'",
         "description: 'Auto BYD in 2048'"),
        ("description: 'Flappy Bird meets 2048—fly through pipes while merging numbered tiles'",
         "description: 'Flappy Bird e 2048 insieme'"),
        ("description: 'Doge 2048 game with Doge meme tiles, perfect for all ages'",
         "description: 'Meme Doge in 2048'"),
        ("description: '2048 Remastered game with 2048 theme, perfect for all ages'",
         "description: '2048 remastered, grafica migliorata'"),
        ("description: 'Hexagonal grid 2048 variant with more strategic gameplay'",
         "description: '2048 su griglia esagonale'"),
        ("'<span class=\"new-badge\">NEW</span>'", "'<span class=\"new-badge\">NUOVO</span>'"),
        ('id="backBtn">Home</button>', 'id="backBtn">Inizio</button>'),
        (
            "description: 'Taylor Swift 2048 game with Taylor Swift theme, perfect for all ages'",
            "description: '2048 a tema Taylor Swift, per tutte le età'",
        ),
        (
            "description: 'Classic 2048 game with adorable cupcake theme, perfect for all ages'",
            "description: '2048 con cupcakes adorabili'",
        ),
    ],
}
SCRIPT_REPL.update(SCRIPT_REPL_WAVE)


def build_index(locale: str) -> None:
    m = META[locale]
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    html = re.sub(r'lang="en"', f'lang="{m["lang"]}"', html, count=1)
    html = re.sub(r"<title>[^<]*</title>", f"<title>{m['title']}</title>", html, count=1)
    html = re.sub(
        r'<meta name="description" content="[^"]*">',
        f'<meta name="description" content="{m["desc"]}">',
        html,
        count=1,
    )
    html = re.sub(r'\s*<link rel="alternate" hreflang="[^"]*"[^>]*>\s*', "\n", html)
    html = re.sub(
        r'<link rel="canonical" href="[^"]*">',
        f'<link rel="canonical" href="{SITE}{m["path"]}">',
        html,
        count=1,
    )
    href = render_hreflang(HUB_HREFLANG_URLS, "    ")
    html = html.replace("<head>", f"<head>\n{href}", 1)
    html = re.sub(r'property="og:url" content="[^"]*"', f'property="og:url" content="{SITE}{m["path"]}"', html)
    html = re.sub(r'property="og:title" content="[^"]*"', f'property="og:title" content="{m["og_title"]}"', html)
    html = re.sub(r'property="og:description" content="[^"]*"', f'property="og:description" content="{m["og_desc"]}"', html)
    html = re.sub(r'property="twitter:url" content="[^"]*"', f'property="twitter:url" content="{SITE}{m["path"]}"', html)
    html = re.sub(r'property="twitter:title" content="[^"]*"', f'property="twitter:title" content="{m["og_title"]}"', html)
    html = re.sub(r'property="twitter:description" content="[^"]*"', f'property="twitter:description" content="{m["og_desc"]}"', html)
    html = html.replace('href="https://2048hub.com/" class="mobile-logo-link"', f'href="{SITE}{m["path"]}" class="mobile-logo-link"')
    html = html.replace('href="https://2048hub.com/" class="sidebar-header"', f'href="{SITE}{m["path"]}" class="sidebar-header"')
    html = inject_lang_nav(html, locale, m["aria"])
    for shared in (
        "hub-analytics-config.js",
        "hub-analytics.js",
        "guides-config.js",
        "hub-game-art.js",
    ):
        html = html.replace(f'src="{shared}"', f'src="../{shared}"')
    html = html.replace("<p class=\"tagline\">Play 2048 Games Online</p>", f"<p class=\"tagline\">{m['tagline']}</p>")
    html = html.replace("<h3 class=\"menu-title\">Choose Game</h3>", f"<h3 class=\"menu-title\">{m['menu']}</h3>")
    html = html.replace('id="backBtn">Home</button>', f'id="backBtn">{m["home"]}</button>')
    html = html.replace("<h2>2048 Game Collection</h2>", f"<h2>{m['welcome_h2']}</h2>")
    html = html.replace(
        "<p>Select your favorite 2048 variant and start playing instantly</p>",
        f"<p>{m['welcome_p']}</p>",
    )
    html = html.replace(
        "<p>2048 Hub is a free online hub for 2048 variants, number puzzles, and arcade classics—pick a game and play instantly in your browser.</p>",
        f"<p>{m['welcome_p']}</p>",
    )
    html = html.replace(
        "2048 Hub is a free browser collection of 2048 variants, puzzles, and arcade games. Play Classic 2048, Cupcakes, Hex, Cats, and more—no download.",
        m["desc"],
    )
    html = html.replace('"inLanguage": "en"', f'"inLanguage": "{m["lang"]}"')
    if m.get("cta_play"):
        html = html.replace(
            f'<a class="hub-cta-primary" href="{SITE}/classic-2048/">Play Classic 2048</a>',
            f'<a class="hub-cta-primary" href="{SITE}/{locale}/classic-2048/">{m["cta_play"]}</a>',
        )
        html = html.replace(
            f'<a class="hub-cta-secondary" href="{SITE}/guides/how-to-beat-2048/">How to beat 2048</a>',
            f'<a class="hub-cta-secondary" href="{SITE}/{locale}/guides/how-to-beat-2048/">{m["cta_guide"]}</a>',
        )
    html = html.replace("<span>Instant Play</span>", f"<span>{m['feat1']}</span>")
    html = html.replace("<span>Multiple Variants</span>", f"<span>{m['feat2']}</span>")
    html = html.replace("<span>Cross Platform</span>", f"<span>{m['feat3']}</span>")
    html = html.replace("<h2>2048 Game Guide & Tips</h2>", f"<h2>{m['guide_h2']}</h2>")
    html = html.replace(
        "<p>Everything you need to know about 2048 games</p>",
        f"<p>{m['guide_p']}</p>",
    )
    html = html.replace(
        "<h3 class=\"faq-question\">How to Win in 2048 Game?</h3>",
        f"<h3 class=\"faq-question\">{m['faq1']}</h3>",
    )
    html = html.replace(
        "<h3 class=\"quick-links-title\">🎯 Quick Game Access</h3>",
        f"<h3 class=\"quick-links-title\">{m['quick']}</h3>",
    )
    html = html.replace(
        "<h3 class=\"quick-links-title\">Quick Game Access</h3>",
        f"<h3 class=\"quick-links-title\">{m['quick']}</h3>",
    )
    html = html.replace(
        "<p>&copy; 2048 Hub - All rights reserved.</p>",
        f"<p>{m['footer1']}</p>",
    )
    html = html.replace(
        "<p>Play the best puzzle games online for free!</p>",
        f"<p>{m['footer2']}</p>",
    )
    html = re.sub(
        r'Ready to put these tips into practice\? <strong>Choose a game from the menu above and start playing!</strong>',
        m["guide_footer"],
        html,
        count=1,
    )
    html = re.sub(
        rf'href="{re.escape(SITE)}/(?!{LOCALE_EXCLUDE}/)([^"/]+)/"',
        rf'href="{SITE}/{locale}/\1/"',
        html,
    )
    html = re.sub(
        rf'"url": "{re.escape(SITE)}/(?!{LOCALE_EXCLUDE}/)([^"/]+)/"',
        rf'"url": "{SITE}/{locale}/\1/"',
        html,
    )
    # Friend links: locale-specific pro sites (Sudoku / Schulte only; no Nerdle/Kakuro)
    html = html.replace('aria-label="Friend links"', f'aria-label="{m["friend_aria"]}"')
    html = html.replace("Friend Links:", m["friend_label"])
    if locale in {"es", "fr", "it", "ja"}:
        html = html.replace('href="https://schultetable.pro/"', f'href="https://schultetable.pro/{locale}/"')
        html = html.replace('href="https://sudokux.pro/"', f'href="https://sudokux.pro/{locale}/"')
    if m.get("list_puzzles"):
        html = html.replace("2048 and number puzzles on 2048 Hub", m["list_puzzles"])
        html = html.replace("Other arcade games on 2048 Hub", m["list_arcade"])
    if m.get("guides_label"):
        html = html.replace('<span class="hub-guides-label">Guides:</span>', f'<span class="hub-guides-label">{m["guides_label"]}</span>')
        html = html.replace('aria-label="Guides"', f'aria-label="{m["guides_aria"]}"')
    if m.get("new_badge"):
        html = html.replace('<span class="new-badge">NEW</span>', f'<span class="new-badge">{m["new_badge"]}</span>')
    if m.get("group_puzzles"):
        html = html.replace('<h4 class="game-group-label">Puzzles</h4>', f'<h4 class="game-group-label">{m["group_puzzles"]}</h4>')
        html = html.replace('<h4 class="game-group-label">Arcade</h4>', f'<h4 class="game-group-label">{m["group_arcade"]}</h4>')
        html = html.replace('<h4 class="game-group-label">Education</h4>', f'<h4 class="game-group-label">{m["group_education"]}</h4>')
    html = apply_hub_guide(html, locale)
    html = keep_english_game_urls(html, locale)
    (ROOT / locale / "index.html").write_text(html, encoding="utf-8")


def inject_lang_nav(html: str, active: str, aria: str) -> str:
    html = re.sub(
        r'<nav class="lang-(?:switch lang-switch--header[^"]*|menu lang-menu--header)"[^>]*>.*?</nav>',
        lang_nav(active, aria=aria),
        html,
        count=1,
        flags=re.DOTALL,
    )
    html = re.sub(
        r'<nav class="lang-(?:switch lang-switch--sidebar[^"]*|menu)"[^>]*>.*?</nav>',
        lang_nav(active, sidebar=True, aria=aria),
        html,
        count=1,
        flags=re.DOTALL,
    )
    html = re.sub(
        r'<nav class="footer-lang"[^>]*>.*?</nav>',
        f'<nav class="footer-lang" aria-label="{aria}"><div class="lang-switch lang-switch--multi">{footer_lang(active)}</div></nav>',
        html,
        count=1,
        flags=re.DOTALL,
    )
    return html


def patch_hub(path: Path, active: str, aria: str = "Language") -> None:
    html = path.read_text(encoding="utf-8")
    html = re.sub(r'\s*<link rel="alternate" hreflang="[^"]*"[^>]*>\s*', "\n", html)
    href = render_hreflang(HUB_HREFLANG_URLS, "    ")
    html = html.replace("<head>", f"<head>\n{href}", 1)
    html = inject_lang_nav(html, active, aria)
    path.write_text(html, encoding="utf-8")


def build_script(locale: str) -> None:
    text = (ROOT / "script.js").read_text(encoding="utf-8")
    for old, new in SCRIPT_REPL[locale]:
        text = text.replace(old, new)
    text = re.sub(
        rf"url: 'https://2048hub\.com/(?!{LOCALE_EXCLUDE}/)([^']+)/'",
        rf"url: '{SITE}/{locale}/\1/'",
        text,
    )
    text = keep_english_game_urls(text, locale)
    (ROOT / locale / "script.js").write_text(text, encoding="utf-8")


def main() -> None:
    # es/fr/it hub pages keep their committed copy. Rebuilding them from the
    # English index drops translations the current replacement table does not cover.
    hub_locales = ("pt", "de", "tr", "ko")
    shutil.copy2(ROOT / "styles.css", ROOT / "ja" / "styles.css")
    for loc in ("es", "fr", "it", *hub_locales):
        d = ROOT / loc
        d.mkdir(exist_ok=True)
        shutil.copy2(ROOT / "styles.css", d / "styles.css")
    for loc in hub_locales:
        d = ROOT / loc
        if (ROOT / "manifest.json").is_file():
            shutil.copy2(ROOT / "manifest.json", d / "manifest.json")
        if (ROOT / "favicon.svg").is_file():
            shutil.copy2(ROOT / "favicon.svg", d / "favicon.svg")
        build_index(loc)
        build_script(loc)
        print(f"hub {loc}/ ok")

    patch_hub(ROOT / "index.html", "en")
    patch_hub(ROOT / "ja" / "index.html", "ja", "言語")
    for loc in ("es", "fr", "it"):
        patch_hub(ROOT / loc / "index.html", loc, META[loc]["aria"])
    print("hub en/ ja/ es/ fr/ it/ nav updated")


if __name__ == "__main__":
    main()
