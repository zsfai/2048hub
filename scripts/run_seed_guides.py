#!/usr/bin/env python3
"""Write English short guides, noindex locale stubs, and guide indexes.

Long-form slugs (how-to-beat-2048, 10-2048-variants-2026) are left untouched.
Short guides are English-only: locale copies are noindex and omitted from hreflang.
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

from hub_lang import html_lang
from locale_wave2 import GUIDE_INDEX

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://2048hub.com"
LOCALES = ("ja", "es", "fr", "it")
LONGFORM = ("how-to-beat-2048", "10-2048-variants-2026")


def hreflang_en(url: str) -> str:
    return (
        f'  <link rel="alternate" hreflang="en" href="{url}">\n'
        f'  <link rel="alternate" hreflang="x-default" href="{url}">'
    )


def en_article(slug: str, title: str, desc: str, sections: list[tuple]) -> str:
    url = f"{SITE}/guides/{slug}/"
    body = []
    for h2, paras, bullets in sections:
        body.append(f'<section class="prose-section"><h2>{html.escape(h2)}</h2>')
        for p in paras:
            body.append(f"<p>{p}</p>")
        if bullets:
            body.append("<ul>")
            for b in bullets:
                body.append(f"<li>{b}</li>")
            body.append("</ul>")
        body.append("</section>")
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "url": url,
        "inLanguage": "en",
        "author": {"@type": "Organization", "name": "2048 Hub"},
        "publisher": {"@type": "Organization", "name": "2048 Hub", "url": f"{SITE}/"},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
    }
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{hreflang_en(url)}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | 2048 Hub</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og-image.png">
<link rel="stylesheet" href="../_shared/article.css">
<link rel="icon" href="../../favicon.svg">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<nav class="site-nav"><a href="{SITE}/">← 2048 Hub</a></nav>
<article>
<header class="article-header"><h1>{html.escape(title)}</h1>
<p class="deck">{html.escape(desc)}</p></header>
{''.join(body)}
<footer class="article-footer"><p><a href="{SITE}/guides/">All guides</a> · <a href="{SITE}/classic-2048/">Classic 2048</a></p></footer>
</article>
</body>
</html>
"""


def stub(loc: str, slug: str, title: str) -> str:
    en = f"{SITE}/guides/{slug}/"
    return f"""<!DOCTYPE html>
<html lang="{html_lang(loc)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, follow">
<title>{html.escape(title)}</title>
<link rel="canonical" href="{en}">
</head>
<body>
<p><a href="{en}">Read this guide in English</a></p>
</body>
</html>
"""


# (slug, title, description, sections[(h2, paragraphs, bullets)])
# Paragraphs may contain inline HTML links.
GUIDES = [
    (
        "how-to-reach-4096-8192",
        "How to Reach 4096 and 8192",
        "After 2048, keep the same corner and snake. This guide covers space, the next 1024 pair, and when to stop forcing merges.",
        [
            (
                "Goal",
                [
                    "The win screen at 2048 is a checkpoint, not the end. 4096 needs two 2048 tiles merged into your anchor corner. 8192 needs the same pattern one tier higher. The board is tighter, so a habit that was good enough for 2048 will fail if you still swipe in four directions.",
                    'Practice on <a href="https://2048hub.com/classic-2048/">Classic 2048</a>. If you are still learning the corner, start with <a href="https://2048hub.com/guides/how-to-beat-2048/">How to Beat 2048</a> before chasing 4096.',
                ],
                [],
            ),
            (
                "Steps",
                ["Treat the highest tile as immovable. Build the partner tile on the edge, not in the center."],
                [
                    "<strong>Lock the corner.</strong> Bottom-right with Down + Right, or bottom-left with Down + Left. Up (or the direction that pulls the anchor out) stays a last resort.",
                    "<strong>Rebuild the snake after 2048.</strong> The new max sits in the corner. The next row should step down: 1024, 512, 256, then smaller working tiles.",
                    "<strong>Make space before the final merge.</strong> If only one empty cell remains, merge 2s and 4s first. A full board dies to the next spawn even when the 2048 pair is ready.",
                    "<strong>Repeat for 8192.</strong> Same two-direction rule. The only change is that one bad swipe costs more turns to repair.",
                ],
            ),
            (
                "Mistakes",
                ["Most post-2048 losses are impatience, not a new secret technique."],
                [
                    "Moving the 2048 out of the corner to chase a small merge.",
                    "Building the second large tile in the middle, where it has no path home.",
                    "Using undo on <a href=\"https://2048hub.com/2048-remastered/\">2048 Remastered</a> as a crutch, then freezing when you return to Classic with no undo.",
                ],
            ),
        ],
    ),
    (
        "2048-vs-threes-history",
        "2048 vs Threes! and History",
        "2048 launched in 2014 as an open-source puzzle inspired by Threes!. The rules look similar and play very differently.",
        [
            (
                "Goal",
                [
                    "Use this page when you want the short history, not a strategy walkthrough. Threes! (2014, Asher Vollmer and team) came first. Gabriele Cirulli released 2048 in March 2014 as a browser game, credited Threes! as inspiration, and published the code. 2048 Hub hosts the classic ruleset, plus later forks.",
                ],
                [],
            ),
            (
                "What actually differs",
                ["Both games slide tiles. The merge math is not the same, so corner advice for 2048 does not transfer one-for-one."],
                [
                    "<strong>2048</strong> merges equal numbers (2+2, 4+4) on a 4×4 grid. A new 2 or 4 appears after each move. The named goal is the 2048 tile.",
                    "<strong>Threes!</strong> combines 1+2 into 3, then doubles from there, with a different next-tile preview. Planning uses that preview; 2048 does not show the next spawn.",
                    "2048 spread because it was easy to clone in a weekend. Most theme games on this site are those clones. True rule changes are listed in the <a href=\"https://2048hub.com/guides/10-2048-variants-2026/\">variants guide</a>.",
                ],
            ),
            (
                "Mistakes",
                ["Calling every 2048 skin a new game, or treating Threes! strategy videos as 2048 tutorials."],
                [
                    "Assuming a high Threes! score means you already know 2048. Relearn the two-direction corner on Classic.",
                    "Skipping the original. Play <a href=\"https://2048hub.com/classic-2048/\">Classic 2048</a> before judging a reskin.",
                ],
            ),
        ],
    ),
    (
        "corner-vs-snake-2048",
        "Corner vs Snake in 2048",
        "Corner and snake are one system: park the max tile, then keep values decreasing along the edge so merges have a home.",
        [
            (
                "Goal",
                [
                    "Players argue about corner versus snake as if they were rival strategies. On a 4×4 Classic board they are the same plan seen from two angles. The corner is where the largest tile stays. The snake is the descending chain that feeds it.",
                ],
                [],
            ),
            (
                "Steps",
                ["Pick the setup before the first swipe and keep it for the whole run."],
                [
                    "<strong>Choose the corner.</strong> Bottom-right (Down + Right) or bottom-left (Down + Left). Do not switch mid-game.",
                    "<strong>Build the snake on that edge.</strong> Example for bottom-right: largest tile in the corner, then the next values stepping left along the bottom row.",
                    "<strong>Check the move, not the merge.</strong> If a swipe merges a 16 but breaks the edge order, skip it.",
                    "Hex boards do not have this corner. Use the <a href=\"https://2048hub.com/guides/hex-2048-strategy-guide/\">Hex 2048 guide</a> instead.",
                ],
            ),
            (
                "Mistakes",
                ["The usual failure is treating the snake as optional decoration."],
                [
                    "A max tile in the corner with random large tiles in the center. That is a corner without a snake, and it stalls.",
                    "A neat edge row whose largest tile is not in the corner. The next merge has nowhere stable to land.",
                    "Practice both pieces together on <a href=\"https://2048hub.com/classic-2048/\">Classic 2048</a>.",
                ],
            ),
        ],
    ),
    (
        "hex-2048-strategy-guide",
        "Hex 2048 Strategy",
        "Hex 2048 uses six directions and spawns two tiles per move. Anchor a rim instead of a corner.",
        [
            (
                "Goal",
                [
                    'Reach high tiles on <a href="https://2048hub.com/hex-2048/">Hex 2048</a> without importing Classic corner habits. There is no stable corner. Each move adds two tiles, so the board fills faster than Classic.',
                ],
                [],
            ),
            (
                "Steps",
                ["Think in edges of the hex, not in Up/Down/Left/Right pairs."],
                [
                    "<strong>Pick one rim</strong> and keep the largest cluster on it. The center is where tiles get trapped.",
                    "<strong>Prefer moves that slide along that rim</strong> over moves that shove the cluster inward.",
                    "<strong>Clear small tiles early.</strong> Two spawns per swipe punish a board that is already half full.",
                    "<strong>Expect to relearn.</strong> A player who regularly hits 2048 on Classic often stalls here until the rim habit replaces the corner habit.",
                ],
            ),
            (
                "Mistakes",
                ["The expensive errors are Classic muscle memory."],
                [
                    "Parking one huge tile and ignoring the rest of the rim.",
                    "Taking every merge even when it pulls the cluster into the center.",
                    "Playing Hex for a calm session. It is the stricter board. For a standard 4×4, go back to Classic.",
                ],
            ),
        ],
    ),
    (
        "couch-2048-guide",
        "Couch 2048 Tips",
        "Couch 2048 is a drag-and-stack merge puzzle. Keep one side as the high-value column and let cascades fall toward it.",
        [
            (
                "Goal",
                [
                    'Build toward 2048 in <a href="https://2048hub.com/couch-2048/">Couch 2048</a> by stacking pieces so equal values meet in a column you chose, instead of scattering merges across the board.',
                ],
                [],
            ),
            (
                "Steps",
                ["The input is a drop, not a four-way swipe. Column choice is the whole strategy."],
                [
                    "<strong>Pick a home column</strong> on the left or right and drop the largest pieces toward it.",
                    "<strong>Set up cascades.</strong> A small tile dropped onto a matching stack should fall into the next match, not sit as a lid on a different value.",
                    "<strong>Do not fill the center first.</strong> Center stacks block the path into your home column.",
                    "<strong>Scan before you release.</strong> If the drop only scores and breaks the column, hold it for a later gap.",
                ],
            ),
            (
                "Mistakes",
                ["Players lose by treating Couch like Classic 2048 swipes."],
                [
                    "Dropping every piece into a random empty slot.",
                    "Capping a tall stack with a value that cannot merge, which freezes that column.",
                    "Chasing a single cascade when the home column is about to overflow.",
                ],
            ),
        ],
    ),
    (
        "flappy-2048-guide",
        "Flappy 2048 Tips",
        "Flappy 2048 fails if you hit a pipe or fill the merge board. Keep altitude steady, then merge small tiles in the gaps.",
        [
            (
                "Goal",
                [
                    'Stay alive in <a href="https://2048hub.com/flappy-2048/">Flappy 2048</a> long enough to merge. Flight and the 2048 grid share your attention, so a perfect corner setup still dies if you clip a pipe.',
                ],
                [],
            ),
            (
                "Steps",
                ["Stabilize flight first. Merge second."],
                [
                    "<strong>Hold a calm altitude</strong> in the gap before you look at the grid.",
                    "<strong>Merge 2s and 4s</strong> when the path is open. Do not start a long setup while you are climbing.",
                    "<strong>Keep empty cells.</strong> A full grid is a second fail state, separate from the pipes.",
                    "<strong>Short taps.</strong> Large flaps spend the height you needed for the next gap.",
                ],
            ),
            (
                "Mistakes",
                ["The hybrid punishes single-task focus."],
                [
                    "Staring at the merge grid and flying into a pipe.",
                    "Ignoring the grid until it is one cell from full.",
                    "Expecting Classic corner strategy to be enough. Tempo matters more here than on a turn-based board.",
                ],
            ),
        ],
    ),
    (
        "cupcakes-2048-guide",
        "2048 Cupcakes Guide",
        "2048 Cupcakes uses Classic 4×4 rules with cupcake tiles. The corner strategy still wins; the theme only changes how tiers look.",
        [
            (
                "Goal",
                [
                    'Reach the top cupcake tier in <a href="https://2048hub.com/2048-cupcakes/">2048 Cupcakes</a>. Equal tiles merge, a new small tile spawns, and the board locks when no moves remain. If you can beat Classic, you can beat Cupcakes with the same plan.',
                ],
                [],
            ),
            (
                "Steps",
                ["Ignore the artwork when you choose a swipe. Read the tier, then move."],
                [
                    "<strong>Anchor a bottom corner</strong> and use only the two directions that push into it.",
                    "<strong>Keep a descending row</strong> beside that corner so the next cupcake tier has a place to land.",
                    "<strong>Merge small tiers when space is tight</strong> instead of breaking the row for a flashy combine.",
                    "New to the rules? Read <a href=\"https://2048hub.com/guides/how-to-beat-2048/\">How to Beat 2048</a>, then come back. Cupcakes is the friendlier skin, not a different puzzle.",
                ],
            ),
            (
                "Mistakes",
                ["Theme games hide the same errors under new art."],
                [
                    "Swiping all four ways because the tiles look different from numbers.",
                    "Assuming a holiday or cupcake edition has new goals. It does not.",
                    "Judging the game as shallow and skipping it if you wanted a teaching board. It is one of the clearer reskins for a first session.",
                ],
            ),
        ],
    ),
    (
        "brain-training-number-puzzles",
        "2048, Sudoku, and Kakuro",
        "Rotate merge puzzles with logic grids. 2048 trains planning under random spawns; Sudoku and Kakuro train deduction with no luck.",
        [
            (
                "Goal",
                [
                    "Use 2048 Hub as a short practice stack, not three unrelated games. A useful session is one Classic run, then one logic grid. You train different skills on purpose instead of grinding a single fail state.",
                ],
                [],
            ),
            (
                "Steps",
                ["Keep each block short enough that you finish it."],
                [
                    '<strong>2048 (about 5 minutes).</strong> Play <a href="https://2048hub.com/classic-2048/">Classic 2048</a> with a fixed corner. Stop at 512 or at the first board lock. The point is the habit, not the high score.',
                    '<strong>Sudoku (one puzzle).</strong> Open <a href="https://2048hub.com/sudoku/">Sudoku</a> on Easy or Medium. Pencil notes are allowed. Do not guess.',
                    '<strong>Kakuro (one puzzle).</strong> Open <a href="https://2048hub.com/kakuro/">Kakuro</a> and fill one run so the sum matches without repeating digits.',
                    "<strong>Name the skill.</strong> If you lost 2048, say whether the corner moved. If you stalled Sudoku, say which cell had two candidates left.",
                ],
            ),
            (
                "Mistakes",
                ["Mixing the rules in your head wastes the session."],
                [
                    "Treating Sudoku like 2048 and clicking fast. Logic grids do not reward speed swipes.",
                    "Treating 2048 like a proof. A random 4 can end a clean board. Retry the same corner instead of inventing a new system.",
                    "Doing only the game you already like. The stack works because the skills are different.",
                ],
            ),
        ],
    ),
    (
        "classroom-brain-breaks-2048",
        "2048 for Classroom Brain Breaks",
        "A 3–8 minute 2048 break works in class when the round has a stop time, a shared strategy prompt, and no account or download.",
        [
            (
                "Goal",
                [
                    'Give students a quiet reset on <a href="https://2048hub.com/classic-2048/">Classic 2048</a> without turning the break into an open-ended game period. 2048 Hub runs in the browser and does not require a login.',
                ],
                [],
            ),
            (
                "Steps",
                ["Structure the minutes so the tab closes on time."],
                [
                    "<strong>State the window.</strong> Three minutes for a younger group, up to eight for older students. A visible timer beats “one more game.”",
                    "<strong>One rule before play.</strong> “Keep your biggest tile in a corner and use two directions.” That is enough. Skip the full guide until after the round.",
                    "<strong>Play silently</strong> on headphones-off devices. Compare boards only when the timer ends.",
                    "<strong>One sentence debrief.</strong> Ask who kept the large tile in the corner, not who scored highest. Then close the tab.",
                    "If you want a non-merge alternative in the same break slot, <a href=\"https://2048hub.com/schulte-grid/\">Schulte Grid</a> is a two-minute focus drill.",
                ],
            ),
            (
                "Mistakes",
                ["The break fails when it has no ending."],
                [
                    "Leaving 2048 up as a reward with no timer.",
                    "Letting the score become the point, which pushes random swiping.",
                    "Assigning a variant with timers or reflexes (Flappy 2048) when you wanted a quiet board.",
                ],
            ),
        ],
    ),
    (
        "mobile-touch-2048-tips",
        "Mobile 2048 Touch Tips",
        "On a phone, open Classic 2048 as a full page, swipe from the center of the grid, and keep the anchor on the bottom so Down is a short gesture.",
        [
            (
                "Goal",
                [
                    'Get the same moves you intend on a touch screen. Mis-swipes, not strategy, are why phone runs die early on <a href="https://2048hub.com/classic-2048/">Classic 2048</a>.',
                ],
                [],
            ),
            (
                "Steps",
                ["Set up the page before you care about the corner."],
                [
                    "<strong>Use the full game page</strong>, not a tiny iframe, so the grid is large enough to swipe.",
                    "<strong>Portrait, bottom anchor.</strong> Down + Left or Down + Right keeps the dangerous direction (Up) as a long, deliberate swipe.",
                    "<strong>Start the gesture in the middle of the grid</strong> and finish past one tile. Short flicks on the edge often register as the wrong axis.",
                    "<strong>Pause after a bad spawn.</strong> A thumb that keeps moving will turn one mistake into three.",
                ],
            ),
            (
                "Mistakes",
                ["Touch losses look like strategy losses."],
                [
                    "Playing inside a small embed where a vertical page scroll steals the swipe.",
                    "Anchoring the top of the board, which makes the common direction an awkward upward flick.",
                    "Holding the phone in one hand and swiping with a thumb that cannot reach the far edge cleanly.",
                ],
            ),
        ],
    ),
    (
        "remastered-undo-practice",
        "2048 Remastered and Undo",
        "Use 2048 Remastered undo to see why a swipe broke the corner, then play Classic with no undo so the habit has to stick.",
        [
            (
                "Goal",
                [
                    'Learn faster without pretending undo is part of classic 2048. <a href="https://2048hub.com/2048-remastered/">2048 Remastered</a> keeps standard merge rules and adds a way to take a move back. <a href="https://2048hub.com/classic-2048/">Classic 2048</a> does not.',
                ],
                [],
            ),
            (
                "Steps",
                ["Undo is a review tool. Limit how you spend it."],
                [
                    "<strong>Play a normal corner setup</strong> (Down + Right or Down + Left).",
                    "<strong>When the max tile leaves the corner, undo once</strong> and name the swipe that did it. Then choose a different move.",
                    "<strong>Cap undos.</strong> Three per game is enough to learn. Unlimited rewind teaches you to swipe without looking.",
                    "<strong>Switch to Classic</strong> for the runs that count. If the habit is real, you will not need the button.",
                ],
            ),
            (
                "Mistakes",
                ["Undo changes the puzzle if you lean on it."],
                [
                    "Rewinding every spawn you dislike. That is a different game from 2048.",
                    "Never looking at the board you restored, so the same Up swipe happens again.",
                    "Comparing Remastered high scores with Classic scores. They are not the same task.",
                ],
            ),
        ],
    ),
    (
        "meme-theme-2048-variants",
        "Meme and Theme 2048 Variants",
        "Doge, Taylor Swift, Cats, and Minecraft 2048 keep Classic rules. Pick them for the theme. Pick Hex or Flappy when you want new rules.",
        [
            (
                "Goal",
                [
                    "Choose a theme board on purpose. A reskin replaces numbers with characters or brands. It does not change the 4×4 merge, the 2/4 spawn, or the corner strategy. Knowing that saves you from hunting for secret mechanics that are not there.",
                ],
                [],
            ),
            (
                "Steps",
                ["Sort the catalog before you click."],
                [
                    '<strong>Same rules, new art:</strong> <a href="https://2048hub.com/doge-2048/">Doge 2048</a>, <a href="https://2048hub.com/taylor-swift-2048/">Taylor Swift 2048</a>, <a href="https://2048hub.com/2048-cats/">2048 Cats</a>, <a href="https://2048hub.com/2048-minecraft/">2048 Minecraft</a>, <a href="https://2048hub.com/2048-cupcakes/">2048 Cupcakes</a>.',
                    "<strong>Play them like Classic.</strong> Bottom corner, two directions, descending edge.",
                    '<strong>Want a real change?</strong> Read <a href="https://2048hub.com/guides/10-2048-variants-2026/">10 Best 2048 Variants in 2026</a> and start with Hex 2048 or Flappy 2048.',
                    "<strong>Use a reskin to teach.</strong> A familiar character makes the next tier obvious for a new player who ignores raw numbers.",
                ],
            ),
            (
                "Mistakes",
                ["Theme is a reason to start, not a reason to change tactics."],
                [
                    "Four-direction swiping because the tiles are pictures.",
                    "Expecting fandom boards to be easier. The spawns are just as random.",
                    "Skipping Classic entirely, then being unable to tell what a later variant changed.",
                ],
            ),
        ],
    ),
    (
        "schulte-grid-focus-training",
        "Schulte Grid and 2048 Warmup",
        "Do one Schulte Grid, then one Classic 2048 run. The grid warms up orderly scanning; 2048 asks you to keep that attention on a corner.",
        [
            (
                "Goal",
                [
                    'A two-part warmup: finish a <a href="https://2048hub.com/schulte-grid/">Schulte Grid</a> by tapping numbers in order, then play <a href="https://2048hub.com/classic-2048/">Classic 2048</a> with a fixed corner. Schulte has no merges. It only trains finding the next item without rushing.',
                ],
                [],
            ),
            (
                "Steps",
                ["Keep the order fixed so you can feel the difference."],
                [
                    "<strong>Schulte first.</strong> Use a 5×5 if you want a short drill, 3×3 if you want it over in under a minute. Tap in order. Do not skip ahead.",
                    "<strong>One sentence between games.</strong> “Next I only use Down and Right” (or Down and Left).",
                    "<strong>One 2048 run.</strong> Stop at the first lock or at 512. The warmup is wasted if it becomes a long score chase.",
                    "<strong>Notice the slip.</strong> If your eyes jumped around the Schulte table, the same rush will show up as random swipes on 2048.",
                ],
            ),
            (
                "Mistakes",
                ["The pair fails when either half turns into a test."],
                [
                    "Restarting Schulte until the time looks impressive.",
                    "Skipping the corner rule because the grid felt easy.",
                    "Doing 2048 first, then Schulte, and calling it a focus exercise. The scan should come before the merges.",
                ],
            ),
        ],
    ),
]

EXISTING = [
    ("how-to-beat-2048", "How to Beat 2048"),
    ("10-2048-variants-2026", "10 Best 2048 Variants in 2026"),
]


def locale_index(loc: str) -> str:
    copy = {
        "ja": (
            "2048攻略",
            "2048の定番手順と、ルールが本当に変わる変種を日本語で読めます。短いガイドは英語版へのリンクです。",
            "2048 Hub に戻る",
            "日本語の長文",
            "英語の短いガイド",
        ),
        "es": (
            "Guías de 2048",
            "Hay dos guías largas en español: la estrategia de la esquina y las variantes. El resto de artículos enlaza a la versión en inglés.",
            "Volver a 2048 Hub",
            "Guías en español",
            "Guías cortas en inglés",
        ),
        "fr": (
            "Guides 2048",
            "Deux guides longs sont en français : la stratégie du coin et les variantes. Les articles courts renvoient vers l’anglais.",
            "Retour à 2048 Hub",
            "Guides en français",
            "Guides courts en anglais",
        ),
        "it": (
            "Guide 2048",
            "Due guide lunghe sono in italiano: la strategia dell’angolo e le varianti. Gli articoli brevi rimandano all’inglese.",
            "Torna a 2048 Hub",
            "Guide in italiano",
            "Guide brevi in inglese",
        ),
        **GUIDE_INDEX,
    }
    h1, desc, back, long_h, short_h = copy[loc]
    long_items = "".join(
        f'<li><a href="{SITE}/{loc}/guides/{slug}/">{html.escape(title)}</a></li>'
        for slug, title in EXISTING
    )
    short_items = "".join(
        f'<li><a href="{SITE}/guides/{slug}/">{html.escape(title)}</a></li>'
        for slug, title, *_ in GUIDES
    )
    url = f"{SITE}/{loc}/guides/"
    return f"""<!DOCTYPE html>
<html lang="{html_lang(loc)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(h1)} | 2048 Hub</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<link rel="stylesheet" href="../../guides/_shared/article.css">
</head>
<body>
<nav class="site-nav"><a href="{SITE}/{loc}/">← {html.escape(back)}</a></nav>
<article>
<header class="article-header"><h1>{html.escape(h1)}</h1><p class="deck">{html.escape(desc)}</p></header>
<section class="prose-section"><h2>{html.escape(long_h)}</h2><ul>{long_items}</ul></section>
<section class="prose-section"><h2>{html.escape(short_h)}</h2><ul>{short_items}</ul></section>
</article>
</body>
</html>
"""


def en_index(entries: list[tuple[str, str]]) -> str:
    url = f"{SITE}/guides/"
    lis = "".join(
        f'<li><a href="{SITE}/guides/{slug}/">{html.escape(title)}</a></li>'
        for slug, title in entries
    )
    items = []
    for i, (slug, title) in enumerate(entries, start=1):
        items.append(
            {
                "@type": "ListItem",
                "position": i,
                "name": title,
                "url": f"{SITE}/guides/{slug}/",
            }
        )
    ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "2048 Hub guides",
        "itemListElement": items,
    }
    desc = "Strategy guides for Classic 2048, higher tiles, and variants on 2048 Hub."
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{hreflang_en(url)}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>2048 Guides | 2048 Hub</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<meta property="og:title" content="2048 Guides">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og-image.png">
<link rel="stylesheet" href="_shared/article.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<nav class="site-nav"><a href="{SITE}/">← 2048 Hub</a></nav>
<article>
<header class="article-header"><h1>2048 guides</h1>
<p class="deck">{desc}</p></header>
<ul>{lis}</ul>
</article>
</body>
</html>
"""


def write_config(entries: list[tuple[str, str]]) -> None:
    lines = [
        "// Hub guide articles. Localized slugs point at /{lang}/guides/ when the page is translated.",
        "window.LOCALIZED_GUIDE_SLUGS = ["
        + ", ".join(json.dumps(s) for s in LONGFORM)
        + "];",
        "window.hubGuides = [",
    ]
    for slug, title in entries:
        lines.append(
            "    { title: "
            + json.dumps(title)
            + ", slug: "
            + json.dumps(slug)
            + ", url: "
            + json.dumps(f"{SITE}/guides/{slug}/")
            + " },"
        )
    lines += [
        "];",
        "window.renderHubGuides = function(container) {",
        "    if (!container || !window.hubGuides || !window.hubGuides.length) return;",
        "    if (container.querySelector('a')) return;",
        "    var m = location.pathname.match(/^\\/(ja|es|fr|it|pt|de|tr|ko)(\\/|$)/);",
        "    var loc = m ? m[1] : '';",
        "    var full = { ja: 1, es: 1, fr: 1, it: 1, pt: 1, de: 1, tr: 1, ko: 1 };",
        "    var labels = { ja: 'すべてのガイド', es: 'Todas las guías', fr: 'Tous les guides', it: 'Tutte le guide', pt: 'Todos os guias', de: 'Alle Anleitungen', tr: 'Tüm rehberler', ko: '모든 공략' };",
        "    var allHref = loc ? 'https://2048hub.com/' + loc + '/guides/' : 'https://2048hub.com/guides/';",
        "    var parts = ['<a href=\"' + allHref + '\">' + (labels[loc] || 'All guides') + '</a>'];",
        "    window.hubGuides.forEach(function(guide) {",
        "        var url = guide.url;",
        "        if (loc && full[loc] && window.LOCALIZED_GUIDE_SLUGS.indexOf(guide.slug) !== -1) {",
        "            url = 'https://2048hub.com/' + loc + '/guides/' + guide.slug + '/';",
        "        }",
        "        parts.push('<span class=\"hub-guides-sep\" aria-hidden=\"true\"> · </span>');",
        "        parts.push('<a href=\"' + url + '\">' + guide.title + '</a>');",
        "    });",
        "    parts.push('<span class=\"hub-guides-sep\" aria-hidden=\"true\"> · </span><a href=\"https://2048hub.com/about/\">About</a>');",
        "    parts.push('<span class=\"hub-guides-sep\" aria-hidden=\"true\"> · </span><a href=\"https://2048hub.com/privacy/\">Privacy</a>');",
        "    container.innerHTML = parts.join('');",
        "};",
        "",
    ]
    (ROOT / "guides-config.js").write_text("\n".join(lines), encoding="utf-8")


def write_shells(locales: tuple[str, ...]) -> None:
    for loc in locales:
        for slug, title, *_rest in GUIDES:
            stub_path = ROOT / loc / "guides" / slug / "index.html"
            stub_path.parent.mkdir(parents=True, exist_ok=True)
            stub_path.write_text(stub(loc, slug, title), encoding="utf-8")
        idx = ROOT / loc / "guides" / "index.html"
        idx.parent.mkdir(parents=True, exist_ok=True)
        idx.write_text(locale_index(loc), encoding="utf-8")
        print("guide shell", loc)


def main() -> None:
    shells = None
    for arg in sys.argv:
        if arg.startswith("--shells="):
            shells = tuple(part for part in arg.split("=", 1)[1].split(",") if part)
    entries = list(EXISTING) + [(s, t) for s, t, *_ in GUIDES]
    if shells:
        write_shells(shells)
        write_config(entries)
        print("shells only", ",".join(shells))
        return
    for slug, title, desc, sections in GUIDES:
        path = ROOT / "guides" / slug / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(en_article(slug, title, desc, sections), encoding="utf-8")
        for loc in LOCALES:
            stub_path = ROOT / loc / "guides" / slug / "index.html"
            stub_path.parent.mkdir(parents=True, exist_ok=True)
            stub_path.write_text(stub(loc, slug, title), encoding="utf-8")
    (ROOT / "guides" / "index.html").write_text(en_index(entries), encoding="utf-8")
    for loc in LOCALES:
        idx = ROOT / loc / "guides" / "index.html"
        idx.parent.mkdir(parents=True, exist_ok=True)
        idx.write_text(locale_index(loc), encoding="utf-8")
    write_config(entries)
    print("short guides", len(GUIDES), "longform left in place", LONGFORM)


if __name__ == "__main__":
    main()
