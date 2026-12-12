#!/usr/bin/env python3
"""Reorder hub sidebar games by popularity, expand full catalog, strip NEW badges."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://2048hub.com"

# Sidebar: 2048 variants only (not puzzles/arcade on the quick-access grid).
POPULARITY_ORDER = [
    "classic-2048",
    "2048-cupcakes",
    "2048-cupcakes-christmas",
    "2048-minecraft",
    "taylor-swift-2048",
    "doge-2048",
    "2048-cats",
    "flappy-2048",
    "2048-princess",
    "hex-2048",
    "2048-remastered",
    "card-2048",
    "couch-2048",
    "2048-byd-cars",
    "flower-field",
]

EN_ONLY_SLUGS = frozenset(
    {
        "out-of-control-ark",
        "volley-random-unblocked",
        "basket-random-unblocked",
        "basketball-legends-unblocked",
        "boxing-random-unblocked",
        "monkey-mart",
    }
)

# id -> (url slug, mark, title, description)
CATALOG: dict[str, tuple[str, str, str, str]] = {
    "classic-2048": (
        "classic-2048",
        "2",
        "Classic 2048",
        "Original 2048 game, simple and easy to learn for beginners",
    ),
    "2048-cupcakes": (
        "2048-cupcakes",
        "C",
        "2048 Cupcakes",
        "Classic 2048 game with adorable cupcake theme, perfect for all ages",
    ),
    "monkey-mart": (
        "monkey-mart",
        "1",
        "Monkey Mart Unblocked",
        "Supermarket tycoon game—stock shelves and grow your store",
    ),
    "geometrydash": (
        "geometrydash",
        "E",
        "Geometry Dash",
        "Rhythm platform game—jump and fly through challenging levels",
    ),
    "chromedino": (
        "chromedino",
        "G",
        "Chrome Dino",
        "Endless runner game—jump cacti like the offline Chrome dinosaur",
    ),
    "sudoku": (
        "sudoku",
        "9",
        "Sudoku",
        "Classic 9×9 number puzzle with notes and hints",
    ),
    "basket-random-unblocked": (
        "basket-random-unblocked",
        "1",
        "Basket Random Unblocked",
        "Physics basketball game with ragdoll players",
    ),
    "basketball-legends-unblocked": (
        "basketball-legends-unblocked",
        "1",
        "Basketball Legends Unblocked",
        "Arcade basketball legends—dunks and special moves",
    ),
    "volley-random-unblocked": (
        "volley-random-unblocked",
        "1",
        "Volley Random Unblocked",
        "Physics volleyball game with unpredictable ragdoll action",
    ),
    "boxing-random-unblocked": (
        "boxing-random-unblocked",
        "1",
        "Boxing Random Unblocked",
        "Physics boxing game—land punches with wobbly fighters",
    ),
    "2048-minecraft": (
        "2048-minecraft",
        "M",
        "2048 Minecraft",
        "Combine Minecraft blocks in this themed 2048 game to reach 2048",
    ),
    "taylor-swift-2048": (
        "taylor-swift-2048",
        "T",
        "Taylor Swift 2048",
        "Taylor Swift 2048 game with Taylor Swift theme, perfect for all ages",
    ),
    "doge-2048": (
        "doge-2048",
        "D",
        "Doge 2048",
        "Doge 2048 game with Doge meme tiles, perfect for all ages",
    ),
    "pacman-3d": (
        "pacman-3d",
        "W",
        "Pacman 3D",
        "3D maze arcade game inspired by Pac-Man",
    ),
    "nerdle": (
        "nerdle",
        "=",
        "Nerdle",
        "Guess the math equation in six tries",
    ),
    "2048-cats": (
        "2048-cats",
        "A",
        "2048 Cats",
        "Merge cats by nobility from alley kitten to Royal Cat",
    ),
    "flappy-2048": (
        "flappy-2048",
        "Y",
        "Flappy 2048",
        "Flappy Bird meets 2048—fly through pipes while merging numbered tiles",
    ),
    "breakout": (
        "breakout",
        "O",
        "Breakout",
        "Classic brick breaker arcade game",
    ),
    "2048-princess": (
        "2048-princess",
        "P",
        "2048 Princess",
        "Merge tiles to reveal Disney princesses in a rose pink theme",
    ),
    "8-puzzle": (
        "8-puzzle",
        "8",
        "8 Puzzle",
        "Classic sliding tile puzzle—order the numbered pieces",
    ),
    "kakuro": (
        "kakuro",
        "#",
        "Kakuro",
        "Cross-sum number puzzle with notes and hints",
    ),
    "schulte-grid": (
        "schulte-grid",
        "S",
        "Schulte Grid",
        "Mental training game—tap numbers in order as fast as you can",
    ),
    "parity": (
        "parity",
        "N",
        "Parity",
        "Black & white number puzzle—flip digits to solve the grid",
    ),
    "hex-2048": (
        "hex-2048",
        "H",
        "Hex 2048",
        "Hexagonal grid 2048 variant with more strategic gameplay",
    ),
    "2048-remastered": (
        "2048-remastered",
        "R",
        "2048 Remastered",
        "2048 Remastered game with 2048 theme, perfect for all ages",
    ),
    "card-2048": (
        "card-2048",
        "K",
        "Card 2048",
        "Card 2048 game with card numbers, perfect for all ages",
    ),
    "couch-2048": (
        "couch-2048",
        "U",
        "Couch 2048",
        "Couch 2048 game with couch theme, perfect for all ages",
    ),
    "2048-byd-cars": (
        "byd-cars",
        "B",
        "2048 BYD Cars",
        "Merge BYD cars to Yangwang U9X — the 503 km/h record hypercar tile",
    ),
    "flower-field": (
        "flower-field",
        "F",
        "2048 Flower Field",
        "Merge seeds into blooms and collect gentle flower messages",
    ),
    "2048-cupcakes-christmas": (
        "2048cupcakes-christmas",
        "X",
        "2048 Cupcakes Christmas",
        "2048 Cupcakes Christmas game with Christmas theme, perfect for all ages",
    ),
    "blackholesquare": (
        "blackholesquare",
        "Q",
        "Black Hole Square",
        "Space puzzle game with black holes",
    ),
    "captaincallisto": (
        "captaincallisto",
        "L",
        "Captain Callisto",
        "Space adventure arcade game",
    ),
    "xx142-b2exe": (
        "xx142-b2exe",
        "Z",
        "xx142-b2.exe",
        "Hacking puzzle game in a terminal style",
    ),
    "out-of-control-ark": (
        "out-of-control-ark",
        "V",
        "2048 Out of Control Ark",
        "Build, defuse & survive in this 2048 ark variant",
    ),
    "astro-math": (
        "astro-math",
        "+",
        "Astro Math",
        "Math & space game—solve equations and blast asteroids",
    ),
}


def game_url(slug: str, locale: str | None) -> str:
    if locale and slug not in EN_ONLY_SLUGS:
        return f"{SITE}/{locale}/{slug}/"
    return f"{SITE}/{slug}/"


def default_block(game_id: str, locale: str | None) -> str:
    slug, mark, title, desc = CATALOG[game_id]
    url = game_url(slug, locale)
    loc = locale or "en"
    comment = " // Replace with actual game URL" if loc == "en" else ""
    return f"""    {{
        id: '{game_id}',
        title: '{title}',
        description: '{desc}',
        mark: '{mark}',
        url: '{url}',{comment}
        iframe: true
    }}"""


def parse_games_by_id(text: str) -> dict[str, str]:
    m = re.search(r"const games = \[(.*?)\n\];", text, re.S)
    if not m:
        raise ValueError("games array not found")
    body = m.group(1)
    blocks = re.findall(
        r"    \{\n        id: '([^']+)',.*?\n    \}",
        body,
        re.S,
    )
    ids = re.findall(r"id: '([^']+)'", body)
    raw_blocks = re.findall(r"(    \{.*?\n    \})", body, re.S)
    out: dict[str, str] = {}
    for gid, block in zip(ids, raw_blocks):
        block = re.sub(r",?\s*\n\s*isNew: true", "", block)
        out[gid] = block
    return out


def build_games_array(existing: dict[str, str], locale: str | None) -> str:
    parts: list[str] = []
    for gid in POPULARITY_ORDER:
        if gid in existing:
            parts.append(existing[gid])
        else:
            parts.append(default_block(gid, locale))
    return "const games = [\n" + ",\n".join(parts) + "\n];"


def patch_script(path: Path, locale: str | None) -> None:
    text = path.read_text(encoding="utf-8")
    existing = parse_games_by_id(text)
    games_js = build_games_array(existing, locale)
    text = re.sub(r"const games = \[.*?\n\];", games_js, text, count=1, flags=re.S)
    text = re.sub(
        r"\n\s*const newBadge = game\.isNew \? '[^']*' : '';\n\s*gameItem\.innerHTML = `\n\s*\$\{newBadge\}",
        "\n        gameItem.innerHTML = `",
        text,
    )
    text = re.sub(
        r"\n\s*const newBadge = game\.isNew \? \"<span class=\\\"new-badge\\\">NEW</span>\" : '';\n\s*gameItem\.innerHTML = `\n\s*\$\{newBadge\}",
        "\n        gameItem.innerHTML = `",
        text,
    )
    path.write_text(encoding="utf-8", data=text)


def strip_new_badges_html(path: Path) -> None:
    html = path.read_text(encoding="utf-8")
    html = re.sub(
        r"\s*<span class=\"new-badge\">[^<]*</span>\s*\n",
        "\n",
        html,
    )
    path.write_text(encoding="utf-8", data=html)


def main() -> None:
    patch_script(ROOT / "script.js", None)
    locales = ("ja", "es", "fr", "it", "pt", "de", "tr", "ko")
    for loc in locales:
        p = ROOT / loc / "script.js"
        if p.is_file():
            patch_script(p, loc)

    index_paths = [ROOT / "index.html", *[ROOT / loc / "index.html" for loc in locales]]
    for p in index_paths:
        if p.is_file():
            strip_new_badges_html(p)

    print(f"patched 2048 sidebar ({len(POPULARITY_ORDER)} games), removed NEW badges")


if __name__ == "__main__":
    main()