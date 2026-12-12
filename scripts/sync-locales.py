#!/usr/bin/env python3
"""Copy games to es/, fr/, it/ and apply localized UI + SEO (mirrors ja/ workflow)."""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

from hub_lang import html_lang, render_hreflang, game_hreflang_urls
from locale_wave2 import (
    BYD_JS_EXTRA as BYD_JS_EXTRA_WAVE,
    CLASSIC_2048_SECTION as CLASSIC_2048_SECTION_WAVE,
    COUCH_2048_BLOCK as COUCH_2048_BLOCK_WAVE,
    COMMON_REPLACEMENTS as COMMON_REPLACEMENTS_WAVE,
    EXPLANATION as EXPLANATION_WAVE,
    GAME_META as GAME_META_WAVE,
    HOW_TO_MARK,
    HTML_EXPLANATION as HTML_EXPLANATION_WAVE,
    LOCALE_INTRO as LOCALE_INTRO_WAVE,
    OG_LOCALE as OG_LOCALE_WAVE,
    PATCH_TAILS,
    UI_PAIRS,
)

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://2048hub.com"
LOCALES = ("es", "fr", "it", "pt", "de", "tr", "ko")

# All game folders under ja/ (hub copies)
def game_slugs() -> list[str]:
    ja = ROOT / "ja"
    skip = {"guides"}
    return sorted(
        p.name
        for p in ja.iterdir()
        if p.is_dir() and p.name not in skip and (ROOT / p.name).is_dir()
    )

GAME_META_ES: dict[str, tuple[str, str]] = {
    "classic-2048": (
        "2048 Clásico - Puzzle gratis | 2048 Hub",
        "Juega al 2048 clásico gratis en línea. Combina números hasta la ficha 2048. Sin descargas.",
    ),
    "byd-cars": (
        "2048 BYD Cars - Puzzle gratis | 2048 Hub",
        "2048 con coches BYD. Combina modelos iguales y alcanza tu puntuación máxima.",
    ),
    "2048-cupcakes": (
        "2048 Cupcakes - Puzzle gratis | 2048 Hub",
        "2048 de cupcakes: combina dulces iguales en este puzzle adorable.",
    ),
    "2048cupcakes-christmas": (
        "2048 Cupcakes Navidad | 2048 Hub",
        "Cupcakes navideños en 2048. ¡Juega gratis en el navegador!",
    ),
    "2048-remastered": (
        "2048 Remastered - Puzzle gratis | 2048 Hub",
        "2048 remasterizado con gráficos mejorados. Juego gratis en línea.",
    ),
    "couch-2048": (
        "Couch 2048 - Puzzle gratis | 2048 Hub",
        "Couch 2048: arrastra piezas y combínalas hasta el 2048.",
    ),
    "doge-2048": (
        "Doge 2048 - Puzzle gratis | 2048 Hub",
        "2048 con memes Doge. Combina fichas y sube de nivel.",
    ),
    "card-2048": (
        "Card 2048 - Puzzle gratis | 2048 Hub",
        "2048 con cartas. Combina números de póker en este puzzle.",
    ),
    "hex-2048": (
        "Hex 2048 - Puzzle gratis | 2048 Hub",
        "2048 en cuadrícula hexagonal. Estrategia y combinaciones.",
    ),
    "schulte-grid": (
        "Cuadrícula Schulte - Entrenamiento | 2048 Hub",
        "Cuadrícula Schulte gratis: toca los números del 1 al final.",
    ),
    "astro-math": (
        "Astro Math - Matemáticas espaciales | 2048 Hub",
        "Puzzle matemático espacial gratis. Resuelve y destruye asteroides.",
    ),
    "taylor-swift-2048": (
        "Taylor Swift 2048 - Puzzle gratis | 2048 Hub",
        "2048 temático de Taylor Swift. Juega gratis en línea.",
    ),
    "2048-princess": (
        "2048 Princess - Puzzle gratis | 2048 Hub",
        "2048 con princesas Disney. Combina fichas en tema rosa.",
    ),
    "2048-cats": (
        "2048 Cats - Puzzle gratis | 2048 Hub",
        "2048 con gatos por nobleza. ¡Llega al Gato Real!",
    ),
    "2048-minecraft": (
        "2048 Minecraft - Puzzle gratis | 2048 Hub",
        "2048 con bloques Minecraft. Combina hasta 2048.",
    ),
    "flappy-2048": (
        "Flappy 2048 - Puzzle gratis | 2048 Hub",
        "Flappy Bird y 2048 juntos. Vuela y combina fichas.",
    ),
    "parity": (
        "Parity - Puzzle de números | 2048 Hub",
        "Puzzle en blanco y negro: invierte números para resolver.",
    ),
    "xx142-b2exe": (
        "xx142-b2.exe - Puzzle hacker | 2048 Hub",
        "Puzzle estilo terminal. Infíltrate y desactiva el núcleo.",
    ),
    "blackholesquare": (
        "Black Hole Square - Puzzle espacial | 2048 Hub",
        "Puzzle espacial con agujeros negros. Juega gratis.",
    ),
    "breakout": (
        "Breakout - Arcade clásico | 2048 Hub",
        "Breakout gratis: rompe ladrillos con la pelota.",
    ),
    "captaincallisto": (
        "Captain Callisto - Aventura espacial | 2048 Hub",
        "Aventura espacial arcade gratis en el navegador.",
    ),
    "chromedino": (
        "Chrome Dino - Corredor infinito | 2048 Hub",
        "El dinosaurio de Chrome. Salta obstáculos sin descargar.",
    ),
    "geometrydash": (
        "Geometry Dash - Ritmo y plataformas | 2048 Hub",
        "Plataformas rítmicas. Supera niveles al ritmo de la música.",
    ),
    "8-puzzle": (
        "8 Puzzle - Puzzle deslizante | 2048 Hub",
        "Puzzle 8 clásico: ordena las fichas deslizantes.",
    ),
    "nerdle": (
        "Nerdle | 2048 Hub",
        "Juega a Nerdle gratis. Adivina la ecuación de 8 caracteres en seis intentos.",
    ),
    "sudoku": (
        "Sudoku | 2048 Hub",
        "Sudoku 9×9 gratis con dificultad Fácil, Medio y Difícil, notas y pistas.",
    ),
    "kakuro": (
        "Kakuro | 2048 Hub",
        "Kakuro gratis de Fácil a Experto, con notas, deshacer y pistas. Sumas cruzadas en el navegador.",
    ),
    "flower-field": (
        "2048 Flower Field - Puzzle gratis | 2048 Hub",
        "Fusiona semillas en flores y recoge mensajes. Misma base que el 2048 clásico, sin descarga.",
    ),
}

GAME_META_FR: dict[str, tuple[str, str]] = {
    "classic-2048": (
        "2048 Classique - Puzzle gratuit | 2048 Hub",
        "Jouez au 2048 classique gratuit en ligne. Fusionnez les tuiles jusqu'à 2048.",
    ),
    "byd-cars": (
        "2048 BYD Cars - Puzzle gratuit | 2048 Hub",
        "2048 avec voitures BYD. Fusionnez les modèles identiques.",
    ),
    "2048-cupcakes": (
        "2048 Cupcakes - Puzzle gratuit | 2048 Hub",
        "2048 cupcakes : fusionnez les gâteaux identiques.",
    ),
    "2048cupcakes-christmas": (
        "2048 Cupcakes Noël | 2048 Hub",
        "Cupcakes de Noël en 2048. Jouez gratuitement dans le navigateur.",
    ),
    "2048-remastered": (
        "2048 Remastered - Puzzle gratuit | 2048 Hub",
        "2048 remasterisé avec de meilleurs graphismes.",
    ),
    "couch-2048": (
        "Couch 2048 - Puzzle gratuit | 2048 Hub",
        "Couch 2048 : glissez et fusionnez jusqu'à 2048.",
    ),
    "doge-2048": (
        "Doge 2048 - Puzzle gratuit | 2048 Hub",
        "2048 avec memes Doge. Fusionnez les tuiles.",
    ),
    "card-2048": (
        "Card 2048 - Puzzle gratuit | 2048 Hub",
        "2048 avec cartes à jouer. Fusionnez les valeurs.",
    ),
    "hex-2048": (
        "Hex 2048 - Puzzle gratuit | 2048 Hub",
        "2048 sur grille hexagonale. Jeu stratégique gratuit.",
    ),
    "schulte-grid": (
        "Grille Schulte - Entraînement | 2048 Hub",
        "Grille Schulte gratuite : touchez les nombres dans l'ordre.",
    ),
    "astro-math": (
        "Astro Math - Maths spatiales | 2048 Hub",
        "Puzzle mathématique spatial gratuit.",
    ),
    "taylor-swift-2048": (
        "Taylor Swift 2048 - Puzzle gratuit | 2048 Hub",
        "2048 thème Taylor Swift. Jouez gratuitement en ligne.",
    ),
    "2048-princess": (
        "2048 Princess - Puzzle gratuit | 2048 Hub",
        "2048 princesses Disney. Fusionnez les tuiles roses.",
    ),
    "2048-cats": (
        "2048 Cats - Puzzle gratuit | 2048 Hub",
        "2048 avec chats par noblesse. Atteignez le Chat Royal !",
    ),
    "2048-minecraft": (
        "2048 Minecraft - Puzzle gratuit | 2048 Hub",
        "2048 blocs Minecraft. Fusionnez jusqu'à 2048.",
    ),
    "flappy-2048": (
        "Flappy 2048 - Puzzle gratuit | 2048 Hub",
        "Flappy Bird rencontre 2048. Volez et fusionnez.",
    ),
    "parity": (
        "Parity - Puzzle de nombres | 2048 Hub",
        "Puzzle noir et blanc : retournez les nombres.",
    ),
    "xx142-b2exe": (
        "xx142-b2.exe - Puzzle hacker | 2048 Hub",
        "Puzzle style terminal. Infiltrez le réseau alien.",
    ),
    "blackholesquare": (
        "Black Hole Square - Puzzle spatial | 2048 Hub",
        "Puzzle spatial avec trous noirs. Gratuit en ligne.",
    ),
    "breakout": (
        "Breakout - Arcade classique | 2048 Hub",
        "Breakout gratuit : cassez les briques.",
    ),
    "captaincallisto": (
        "Captain Callisto - Aventure spatiale | 2048 Hub",
        "Aventure spatiale arcade gratuite.",
    ),
    "chromedino": (
        "Chrome Dino - Course infinie | 2048 Hub",
        "Le dinosaure Chrome. Sautez les cactus.",
    ),
    "geometrydash": (
        "Geometry Dash - Plateforme rythmique | 2048 Hub",
        "Plateforme au rythme de la musique.",
    ),
    "8-puzzle": (
        "8 Puzzle - Puzzle coulissant | 2048 Hub",
        "Puzzle 8 classique : rangez les tuiles.",
    ),
    "nerdle": (
        "Nerdle | 2048 Hub",
        "Jouez à Nerdle gratuitement. Devinez l'équation de 8 caractères en six essais.",
    ),
    "sudoku": (
        "Sudoku | 2048 Hub",
        "Sudoku 9×9 gratuit avec niveaux Facile, Moyen et Difficile, notes et indices.",
    ),
    "kakuro": (
        "Kakuro | 2048 Hub",
        "Kakuro gratuit de Facile à Expert, avec notes, annuler et indices. Sommes croisées dans le navigateur.",
    ),
    "flower-field": (
        "2048 Flower Field - Puzzle gratuit | 2048 Hub",
        "Fusionnez des graines en fleurs et collectez des messages. Même base que le 2048 classique, sans téléchargement.",
    ),
}

GAME_META_IT: dict[str, tuple[str, str]] = {
    "classic-2048": (
        "2048 Classico - Puzzle gratis | 2048 Hub",
        "Gioca al 2048 classico gratis online. Unisci i numeri fino alla tessera 2048.",
    ),
    "byd-cars": (
        "2048 BYD Cars - Puzzle gratis | 2048 Hub",
        "2048 con auto BYD. Unisci modelli uguali e batti il record.",
    ),
    "2048-cupcakes": (
        "2048 Cupcakes - Puzzle gratis | 2048 Hub",
        "2048 cupcakes: unisci dolci uguali in questo puzzle adorabile.",
    ),
    "2048cupcakes-christmas": (
        "2048 Cupcakes Natale | 2048 Hub",
        "Cupcakes natalizi in 2048. Gioca gratis nel browser.",
    ),
    "2048-remastered": (
        "2048 Remastered - Puzzle gratis | 2048 Hub",
        "2048 remastered con grafica migliorata. Gioco gratis online.",
    ),
    "couch-2048": (
        "Couch 2048 - Puzzle gratis | 2048 Hub",
        "Couch 2048: trascina e unisci le tessere fino al 2048.",
    ),
    "doge-2048": (
        "Doge 2048 - Puzzle gratis | 2048 Hub",
        "2048 con meme Doge. Unisci le tessere e sali di livello.",
    ),
    "card-2048": (
        "Card 2048 - Puzzle gratis | 2048 Hub",
        "2048 con carte. Unisci i valori delle carte da gioco.",
    ),
    "hex-2048": (
        "Hex 2048 - Puzzle gratis | 2048 Hub",
        "2048 su griglia esagonale. Strategia e combinazioni.",
    ),
    "schulte-grid": (
        "Griglia Schulte - Allenamento | 2048 Hub",
        "Griglia Schulte gratis: tocca i numeri in ordine dal 1 alla fine.",
    ),
    "astro-math": (
        "Astro Math - Matematica spaziale | 2048 Hub",
        "Puzzle matematico spaziale gratis. Distruggi gli asteroidi.",
    ),
    "taylor-swift-2048": (
        "Taylor Swift 2048 - Puzzle gratis | 2048 Hub",
        "2048 a tema Taylor Swift. Gioca gratis online.",
    ),
    "2048-princess": (
        "2048 Princess - Puzzle gratis | 2048 Hub",
        "2048 principesse Disney. Unisci tessere rosa.",
    ),
    "2048-cats": (
        "2048 Cats - Puzzle gratis | 2048 Hub",
        "2048 con gatti per nobiltà. Raggiungi il Gatto Reale!",
    ),
    "2048-minecraft": (
        "2048 Minecraft - Puzzle gratis | 2048 Hub",
        "2048 con blocchi Minecraft. Unisci fino al 2048.",
    ),
    "flappy-2048": (
        "Flappy 2048 - Puzzle gratis | 2048 Hub",
        "Flappy Bird e 2048 insieme. Vola e unisci le tessere.",
    ),
    "parity": (
        "Parity - Puzzle numerico | 2048 Hub",
        "Puzzle bianco e nero: inverti i numeri per risolvere.",
    ),
    "xx142-b2exe": (
        "xx142-b2.exe - Puzzle hacker | 2048 Hub",
        "Puzzle stile terminale. Infiltrati e disattiva il nucleo.",
    ),
    "blackholesquare": (
        "Black Hole Square - Puzzle spaziale | 2048 Hub",
        "Puzzle spaziale con buchi neri. Gioca gratis.",
    ),
    "breakout": (
        "Breakout - Arcade classico | 2048 Hub",
        "Breakout gratis: rompi i mattoni con la palla.",
    ),
    "captaincallisto": (
        "Captain Callisto - Avventura spaziale | 2048 Hub",
        "Avventura spaziale arcade gratis nel browser.",
    ),
    "chromedino": (
        "Chrome Dino - Corsa infinita | 2048 Hub",
        "Il dinosauro di Chrome. Salta gli ostacoli senza scaricare.",
    ),
    "geometrydash": (
        "Geometry Dash - Ritmo e piattaforme | 2048 Hub",
        "Piattaforme ritmiche. Supera i livelli a tempo di musica.",
    ),
    "8-puzzle": (
        "8 Puzzle - Puzzle scorrevole | 2048 Hub",
        "Puzzle 8 classico: ordina le tessere scorrevoli.",
    ),
    "nerdle": (
        "Nerdle | 2048 Hub",
        "Gioca a Nerdle gratis. Indovina l'equazione di 8 caratteri in sei tentativi.",
    ),
    "sudoku": (
        "Sudoku | 2048 Hub",
        "Sudoku 9×9 gratis con difficoltà Facile, Medio e Difficile, note e suggerimenti.",
    ),
    "kakuro": (
        "Kakuro | 2048 Hub",
        "Kakuro gratis da Facile a Esperto, con note, annulla e suggerimenti. Somme incrociate nel browser.",
    ),
    "flower-field": (
        "2048 Flower Field - Puzzle gratis | 2048 Hub",
        "Unisci semi in fiori e raccogli messaggi. Stessa base del 2048 classico, senza download.",
    ),
}

GAME_META_BY_LOCALE = {"es": GAME_META_ES, "fr": GAME_META_FR, "it": GAME_META_IT}
GAME_META_BY_LOCALE.update(GAME_META_WAVE)
OG_LOCALE = {"es": "es_ES", "fr": "fr_FR", "it": "it_IT"}
OG_LOCALE.update(OG_LOCALE_WAVE)

LOCALE_INTRO = {
    "es": {
        "byd-cars": "¡Combina coches BYD y crea tu <strong>auto soñado</strong>!",
        "2048-cupcakes": "¡Únete a los <strong>cupcakes</strong>!",
        "2048cupcakes-christmas": "¡Combina <strong>cupcakes navideños</strong>!",
        "default": "¡Fusiona las <strong>fichas</strong>!",
    },
    "fr": {
        "byd-cars": "Fusionnez les BYD et créez votre <strong>voiture de rêve</strong> !",
        "2048-cupcakes": "Rejoignez les <strong>cupcakes</strong> !",
        "2048cupcakes-christmas": "Fusionnez les <strong>cupcakes de Noël</strong> !",
        "default": "Fusionnez les <strong>tuiles</strong> !",
    },
    "it": {
        "byd-cars": "Unisci le BYD e crea la tua <strong>auto dei sogni</strong>!",
        "2048-cupcakes": "Unisciti ai <strong>cupcakes</strong>!",
        "2048cupcakes-christmas": "Unisci i <strong>cupcakes di Natale</strong>!",
        "default": "Unisci le <strong>tessere</strong>!",
    },
}
LOCALE_INTRO.update(LOCALE_INTRO_WAVE)

EXPLANATION = {
    "es": (
        '<strong class=\\"important\\">Cómo jugar:</strong> '
        'Usa las <strong>flechas</strong> para mover las fichas. '
        'Si dos fichas iguales se tocan, <strong>¡se fusionan!</strong>'
    ),
    "fr": (
        '<strong class=\\"important\\">Comment jouer :</strong> '
        'Utilisez les <strong>flèches</strong> pour déplacer les tuiles. '
        'Deux tuiles identiques <strong>fusionnent</strong> au contact !'
    ),
    "it": (
        '<strong class=\\"important\\">Come giocare:</strong> '
        'Usa le <strong>frecce</strong> per spostare le tessere. '
        'Due tessere uguali <strong>si uniscono</strong> al contatto!'
    ),
}
EXPLANATION.update(EXPLANATION_WAVE)

HTML_EXPLANATION = {
    "es": (
        '<strong class="important">Cómo jugar:</strong> '
        'Usa las <strong>flechas</strong> para mover las fichas. '
    ),
    "fr": (
        '<strong class="important">Comment jouer :</strong> '
        'Utilisez les <strong>flèches</strong> pour déplacer les tuiles. '
    ),
    "it": (
        '<strong class="important">Come giocare:</strong> '
        'Usa le <strong>frecce</strong> per spostare le tessere. '
    ),
}
HTML_EXPLANATION.update(HTML_EXPLANATION_WAVE)

COMMON_REPLACEMENTS = {
    "es": [
        ("Join the numbers and get to the <strong>2048 tile!</strong>",
         "¡Combina números y llega a la <strong>ficha 2048</strong>!"),
        ("Join the numbers to find the <strong>last Disney princess!</strong>",
         "¡Combina números y encuentra la <strong>última princesa Disney</strong>!"),
        ("Merge cats by nobility to reach the <strong>Royal Cat!</strong>",
         "¡Combina gatos por nobleza y alcanza el <strong>Gato Real</strong>!"),
        ("Merge BYD cars and create your <strong>Dream Car!</strong>",
         "¡Combina coches BYD y crea tu <strong>auto soñado</strong>!"),
        ("Join the <strong>Cupcakes!</strong>", "¡Únete a los <strong>cupcakes</strong>!"),
        ("New Game", "Nueva partida"),
        ("Play Again", "Jugar de nuevo"),
        ("Keep going", "Seguir"),
        ("Try again", "Reintentar"),
        ("Retry", "Reintentar"),
        ('content: "Score"', 'content: "Puntos"'),
        ('content: "Best"', 'content: "Mejor"'),
        ("nobilta", "nobiltà"),
        ("per nobilta", "per nobiltà"),
        ("gatti per nobilta", "gatti per nobiltà"),
        ("You win!", "¡Ganaste!"),
        ("Game over!", "¡Fin del juego!"),
        ("All hail the Royal Cat!", "¡Larga vida al Gato Real!"),
        ("Hex 2048", "Hex 2048"),
        ("Merge the numbers and reach", "Combina números y alcanza"),
        (" or even ", " o incluso "),
        ("<h1>Schulte Grid</h1>", "<h1>Cuadrícula Schulte</h1>"),
        ("Mental Training Game - Click the numbers in order starting from 1 to the last number.",
         "Entrenamiento mental: toca los números del 1 al final en orden."),
        ("Select Grid Size:", "Tamaño de cuadrícula:"),
        ("3x3 (Easy)", "3×3 (Fácil)"),
        ("4x4 (Medium)", "4×4 (Medio)"),
        ("5x5 (Hard)", "5×5 (Difícil)"),
        ("6x6 (Expert)", "6×6 (Experto)"),
        ("7x7 (Master)", "7×7 (Maestro)"),
        ("Game Complete!", "¡Completado!"),
        ("WELL DONE!", "¡BIEN HECHO!"),
        ("Restart", "Reiniciar"),
        ("Next Level", "Siguiente nivel"),
        ("Start Game", "Empezar"),
        ("Play Game", "Jugar"),
        ("Use your arrow keys or swipe to combine similar Doges and score points! ",
         "¡Usa flechas o desliza para combinar Doges iguales y sumar puntos! "),
        ("Unlock all 11 doges to win!", "¡Desbloquea los 11 doges para ganar!"),
        ("&copy; 2048 Hub - All rights reserved.", "&copy; 2048 Hub - Todos los derechos reservados."),
        ("Schulte Grid - Mental Training Game", "Cuadrícula Schulte - Entrenamiento mental"),
        ("<strong class=\"important\">Tile Legend:</strong>", "<strong class=\"important\">Leyenda de fichas:</strong>"),
        ("NEW GAME", "NUEVA PARTIDA"),
        ("Guess the 8-character equation in 6 tries", "Adivina la ecuación de 8 caracteres en 6 intentos"),
        ("Classic 9×9 number puzzle", "Puzzle numérico clásico 9×9"),
        ("Cross-sum number puzzle · Easy to Expert", "Puzzle de sumas cruzadas · De Fácil a Experto"),
        ("Cross-sum number puzzle", "Puzzle de sumas cruzadas"),
        ("Difficulty", "Dificultad"),
        (">Easy<", ">Fácil<"),
        (">Normal<", ">Normal<"),
        (">Medium<", ">Medio<"),
        (">Hard<", ">Difícil<"),
        (">Expert<", ">Experto<"),
        ("New Puzzle", "Nuevo puzzle"),
        ("Reveal", "Revelar"),
        (">Notes<", ">Notas<"),
        ("Erase", "Borrar"),
        ("Undo", "Deshacer"),
        ("Hint", "Pista"),
        ("Check", "Comprobar"),
        ('data-msg-invalid="Not a valid equation"', 'data-msg-invalid="Ecuación no válida"'),
        ('data-msg-win="You solved it!"', 'data-msg-win="¡Lo resolviste!"'),
        ('data-msg-lose="Out of tries. Answer:"', 'data-msg-lose="Sin intentos. Respuesta:"'),
        ('data-msg-time="Time"', 'data-msg-time="Tiempo"'),
        ('data-msg-enter="Enter"', 'data-msg-enter="Intro"'),
        ('data-msg-back="Back"', 'data-msg-back="Borrar"'),
        ("Professional version:", "Versión profesional:"),
        ('href="https://nerdle.pro/"', 'href="https://nerdle.pro/es/"'),
        ('href="https://sudokux.pro/"', 'href="https://sudokux.pro/es/"'),
        ('href="https://kakuro.pro/"', 'href="https://kakuro.pro/es/"'),
        ('href="https://schultetable.pro/"', 'href="https://schultetable.pro/es/"'),
        ('data-msg-win="Puzzle complete!"', 'data-msg-win="¡Puzzle completo!"'),
        ('data-msg-ok="Looking good"', 'data-msg-ok="Todo bien"'),
        ('data-msg-errors="Conflicts found"', 'data-msg-errors="Hay conflictos"'),
        ('data-msg-errors="Conflicts or wrong sums"', 'data-msg-errors="Conflictos o sumas incorrectas"'),
        ('data-msg-notes="Notes"', 'data-msg-notes="Notas"'),
        ('data-msg-hint-none="No empty cell left"', 'data-msg-hint-none="No quedan celdas vacías"'),
        ("How do you play Nerdle?", "¿Cómo se juega a Nerdle?"),
        ("Is Nerdle free?", "¿Nerdle es gratis?"),
        ("How do you play Sudoku?", "¿Cómo se juega al Sudoku?"),
        ("Is Sudoku free?", "¿El Sudoku es gratis?"),
        ("How do you play Kakuro?", "¿Cómo se juega al Kakuro?"),
        ("Is Kakuro free?", "¿El Kakuro es gratis?"),
        ("Nerdle on 2048 Hub", "Nerdle en 2048 Hub"),
        ("Sudoku on 2048 Hub", "Sudoku en 2048 Hub"),
        ("Kakuro on 2048 Hub", "Kakuro en 2048 Hub"),
        ("← Home · 2048 Hub", "← Inicio · 2048 Hub"),
        ("Time: 0s", "Tiempo: 0s"),
        ("Enter valid 8-character equations (digits and + − × ÷ =). Green means correct place, purple means wrong place, gray means not in the equation.",
         "Introduce ecuaciones válidas de 8 caracteres (dígitos y + − × ÷ =). Verde: lugar correcto; morado: está pero mal colocado; gris: no está."),
        ("Fill the 9×9 grid so every row, column, and 3×3 box contains the digits 1–9 exactly once. Use notes, hints, and check as needed.",
         "Rellena la cuadrícula 9×9 para que cada fila, columna y bloque 3×3 tenga los dígitos 1–9 una sola vez. Usa notas, pistas y comprobar."),
        ("Fill white cells with digits 1–9 so each across/down run matches its clue sum. Digits never repeat inside a run. Use pencil notes and undo on tougher Expert grids.",
         "Rellena las casillas blancas con 1–9 para que cada suma horizontal/vertical coincida. No repitas dígitos en una misma racha. Usa notas y deshacer en los tableros Experto."),
        ("Fill white cells with digits 1–9 so each across/down run matches its clue sum. Digits never repeat inside a run.",
         "Rellena las casillas blancas con 1–9 para que cada suma horizontal/vertical coincida. No repitas dígitos en una misma racha."),
        ("Yes. Play in the browser on 2048 Hub.", "Sí. Juega en el navegador en 2048 Hub."),
        ("Guess the hidden 8-character math equation in six tries. Free Wordle-style number puzzle on 2048 Hub.",
         "Adivina la ecuación matemática oculta de 8 caracteres en seis intentos. Puzzle numérico gratis en 2048 Hub."),
        ("Classic 9×9 Sudoku with Easy, Medium, and Hard puzzles, pencil notes, hints, and a timer. Free on 2048 Hub.",
         "Sudoku 9×9 clásico con Fácil, Medio y Difícil, notas, pistas y temporizador. Gratis en 2048 Hub."),
        ("Cross-sum Kakuro with Easy, Medium, Hard, and Expert boards, pencil notes, undo, and hints. Free on 2048 Hub.",
         "Kakuro de sumas cruzadas con Fácil, Medio, Difícil y Experto, notas, deshacer y pistas. Gratis en 2048 Hub."),
        ("Cross-sum Kakuro puzzles with Easy, Medium, and Hard boards. Fill runs so sums match without repeating 1–9. Free on 2048 Hub.",
         "Kakuro de sumas cruzadas con tableros Fácil, Medio y Difícil. Gratis en 2048 Hub."),
        ('"name": "Home"', '"name": "Inicio"'),
    ],
    "fr": [
        ("Join the numbers and get to the <strong>2048 tile!</strong>",
         "Fusionnez les nombres pour atteindre la <strong>tuile 2048</strong> !"),
        ("Join the numbers to find the <strong>last Disney princess!</strong>",
         "Fusionnez pour trouver la <strong>dernière princesse Disney</strong> !"),
        ("Merge cats by nobility to reach the <strong>Royal Cat!</strong>",
         "Fusionnez les chats par noblesse pour atteindre le <strong>Chat Royal</strong> !"),
        ("Merge BYD cars and create your <strong>Dream Car!</strong>",
         "Fusionnez les BYD et créez votre <strong>voiture de rêve</strong> !"),
        ("Join the <strong>Cupcakes!</strong>", "Rejoignez les <strong>cupcakes</strong> !"),
        ("New Game", "Nouvelle partie"),
        ("Play Again", "Rejouer"),
        ("Keep going", "Continuer"),
        ("Try again", "Réessayer"),
        ("Retry", "Réessayer"),
        ('content: "Score"', 'content: "Points"'),
        ('content: "Best"', 'content: "Meilleur"'),
        ("jusqu au", "jusqu'au"),
        ("You win!", "Victoire !"),
        ("Game over!", "Partie terminée !"),
        ("All hail the Royal Cat!", "Vive le Chat Royal !"),
        ("Merge the numbers and reach", "Fusionnez les nombres et atteignez"),
        (" or even ", " ou même "),
        ("<h1>Schulte Grid</h1>", "<h1>Grille Schulte</h1>"),
        ("Mental Training Game - Click the numbers in order starting from 1 to the last number.",
         "Entraînement : touchez les nombres de 1 à la fin dans l'ordre."),
        ("Select Grid Size:", "Taille de grille :"),
        ("3x3 (Easy)", "3×3 (Facile)"),
        ("4x4 (Medium)", "4×4 (Moyen)"),
        ("5x5 (Hard)", "5×5 (Difficile)"),
        ("6x6 (Expert)", "6×6 (Expert)"),
        ("7x7 (Master)", "7×7 (Maître)"),
        ("Game Complete!", "Terminé !"),
        ("WELL DONE!", "BRAVO !"),
        ("Restart", "Recommencer"),
        ("Next Level", "Niveau suivant"),
        ("Start Game", "Jouer"),
        ("Play Game", "Jouer"),
        ("Use your arrow keys or swipe to combine similar Doges and score points! ",
         "Flèches ou glisser pour fusionner les Doges identiques ! "),
        ("Unlock all 11 doges to win!", "Débloquez les 11 doges pour gagner !"),
        ("jusqu au", "jusqu'au"),
        ("&copy; 2048 Hub - All rights reserved.", "&copy; 2048 Hub - Tous droits réservés."),
        ("Schulte Grid - Mental Training Game", "Grille Schulte - Entraînement mental"),
        ("<strong class=\"important\">Tile Legend:</strong>", "<strong class=\"important\">Légende des tuiles :</strong>"),
        ("NEW GAME", "NOUVELLE PARTIE"),
        ("Guess the 8-character equation in 6 tries", "Devinez l'équation de 8 caractères en 6 essais"),
        ("Classic 9×9 number puzzle", "Puzzle numérique classique 9×9"),
        ("Cross-sum number puzzle · Easy to Expert", "Puzzle de sommes croisées · De Facile à Expert"),
        ("Cross-sum number puzzle", "Puzzle de sommes croisées"),
        ("Difficulty", "Difficulté"),
        (">Easy<", ">Facile<"),
        (">Normal<", ">Normal<"),
        (">Medium<", ">Moyen<"),
        (">Hard<", ">Difficile<"),
        (">Expert<", ">Expert<"),
        ("New Puzzle", "Nouveau puzzle"),
        ("Reveal", "Révéler"),
        (">Notes<", ">Notes<"),
        ("Erase", "Effacer"),
        ("Undo", "Annuler"),
        ("Hint", "Indice"),
        ("Check", "Vérifier"),
        ('data-msg-invalid="Not a valid equation"', 'data-msg-invalid="Équation invalide"'),
        ('data-msg-win="You solved it!"', 'data-msg-win="Bravo !"'),
        ('data-msg-lose="Out of tries. Answer:"', 'data-msg-lose="Plus d\'essais. Réponse :"'),
        ('data-msg-time="Time"', 'data-msg-time="Temps"'),
        ('data-msg-enter="Enter"', 'data-msg-enter="Entrée"'),
        ('data-msg-back="Back"', 'data-msg-back="Retour"'),
        ("Professional version:", "Version professionnelle:"),
        ('href="https://nerdle.pro/"', 'href="https://nerdle.pro/fr/"'),
        ('href="https://sudokux.pro/"', 'href="https://sudokux.pro/fr/"'),
        ('href="https://kakuro.pro/"', 'href="https://kakuro.pro/fr/"'),
        ('href="https://schultetable.pro/"', 'href="https://schultetable.pro/fr/"'),
        ('data-msg-win="Puzzle complete!"', 'data-msg-win="Puzzle terminé !"'),
        ('data-msg-ok="Looking good"', 'data-msg-ok="Tout est bon"'),
        ('data-msg-errors="Conflicts found"', 'data-msg-errors="Conflits détectés"'),
        ('data-msg-errors="Conflicts or wrong sums"', 'data-msg-errors="Conflits ou sommes incorrectes"'),
        ('data-msg-notes="Notes"', 'data-msg-notes="Notes"'),
        ('data-msg-hint-none="No empty cell left"', 'data-msg-hint-none="Plus de case vide"'),
        ("How do you play Nerdle?", "Comment jouer à Nerdle ?"),
        ("Is Nerdle free?", "Nerdle est-il gratuit ?"),
        ("How do you play Sudoku?", "Comment jouer au Sudoku ?"),
        ("Is Sudoku free?", "Le Sudoku est-il gratuit ?"),
        ("How do you play Kakuro?", "Comment jouer au Kakuro ?"),
        ("Is Kakuro free?", "Le Kakuro est-il gratuit ?"),
        ("Nerdle on 2048 Hub", "Nerdle sur 2048 Hub"),
        ("Sudoku on 2048 Hub", "Sudoku sur 2048 Hub"),
        ("Kakuro on 2048 Hub", "Kakuro sur 2048 Hub"),
        ("← Home · 2048 Hub", "← Accueil · 2048 Hub"),
        ("Time: 0s", "Temps : 0s"),
        ("Enter valid 8-character equations (digits and + − × ÷ =). Green means correct place, purple means wrong place, gray means not in the equation.",
         "Saisissez des équations valides de 8 caractères (chiffres et + − × ÷ =). Vert : bonne place ; violet : présent ailleurs ; gris : absent."),
        ("Fill the 9×9 grid so every row, column, and 3×3 box contains the digits 1–9 exactly once. Use notes, hints, and check as needed.",
         "Remplissez la grille 9×9 pour que chaque ligne, colonne et bloc 3×3 contienne les chiffres 1–9 une seule fois."),
        ("Fill white cells with digits 1–9 so each across/down run matches its clue sum. Digits never repeat inside a run. Use pencil notes and undo on tougher Expert grids.",
         "Remplissez les cases blanches avec 1–9 pour que chaque somme corresponde. Pas de chiffre répété dans une même série. Utilisez notes et annuler sur les grilles Expert."),
        ("Fill white cells with digits 1–9 so each across/down run matches its clue sum. Digits never repeat inside a run.",
         "Remplissez les cases blanches avec 1–9 pour que chaque somme corresponde. Pas de chiffre répété dans une même série."),
        ("Yes. Play in the browser on 2048 Hub.", "Oui. Jouez dans le navigateur sur 2048 Hub."),
        ("Guess the hidden 8-character math equation in six tries. Free Wordle-style number puzzle on 2048 Hub.",
         "Devinez l'équation mathématique cachée de 8 caractères en six essais. Puzzle gratuit sur 2048 Hub."),
        ("Classic 9×9 Sudoku with Easy, Medium, and Hard puzzles, pencil notes, hints, and a timer. Free on 2048 Hub.",
         "Sudoku 9×9 classique avec Facile, Moyen et Difficile, notes, indices et chronomètre. Gratuit sur 2048 Hub."),
        ("Cross-sum Kakuro with Easy, Medium, Hard, and Expert boards, pencil notes, undo, and hints. Free on 2048 Hub.",
         "Kakuro de sommes croisées avec Facile, Moyen, Difficile et Expert, notes, annuler et indices. Gratuit sur 2048 Hub."),
        ("Cross-sum Kakuro puzzles with Easy, Medium, and Hard boards. Fill runs so sums match without repeating 1–9. Free on 2048 Hub.",
         "Kakuro de sommes croisées avec plateaux Facile, Moyen et Difficile. Gratuit sur 2048 Hub."),
        ('"name": "Home"', '"name": "Accueil"'),
    ],
    "it": [
        ("Join the numbers and get to the <strong>2048 tile!</strong>",
         "Unisci i numeri e raggiungi la <strong>tessera 2048</strong>!"),
        ("Join the numbers to find the <strong>last Disney princess!</strong>",
         "Unisci i numeri e trova l'<strong>ultima principessa Disney</strong>!"),
        ("Merge cats by nobility to reach the <strong>Royal Cat!</strong>",
         "Unisci i gatti per nobiltà e raggiungi il <strong>Gatto Reale</strong>!"),
        ("Merge BYD cars and create your <strong>Dream Car!</strong>",
         "Unisci le BYD e crea la tua <strong>auto dei sogni</strong>!"),
        ("Join the <strong>Cupcakes!</strong>", "Unisciti ai <strong>cupcakes</strong>!"),
        ("New Game", "Nuova partita"),
        ("Play Again", "Gioca ancora"),
        ("Keep going", "Continua"),
        ("Try again", "Riprova"),
        ("Retry", "Riprova"),
        ('content: "Score"', 'content: "Punteggio"'),
        ('content: "Best"', 'content: "Record"'),
        ("You win!", "Hai vinto!"),
        ("Game over!", "Fine partita!"),
        ("All hail the Royal Cat!", "Lunga vita al Gatto Reale!"),
        ("Merge the numbers and reach", "Unisci i numeri e raggiungi"),
        (" or even ", " o anche "),
        ("<h1>Schulte Grid</h1>", "<h1>Griglia Schulte</h1>"),
        ("Mental Training Game - Click the numbers in order starting from 1 to the last number.",
         "Allenamento: tocca i numeri da 1 alla fine in ordine."),
        ("Select Grid Size:", "Dimensione griglia:"),
        ("3x3 (Easy)", "3×3 (Facile)"),
        ("4x4 (Medium)", "4×4 (Medio)"),
        ("5x5 (Hard)", "5×5 (Difficile)"),
        ("6x6 (Expert)", "6×6 (Esperto)"),
        ("7x7 (Master)", "7×7 (Maestro)"),
        ("Game Complete!", "Completato!"),
        ("WELL DONE!", "OTTIMO!"),
        ("Restart", "Ricomincia"),
        ("Next Level", "Livello successivo"),
        ("Start Game", "Inizia"),
        ("Play Game", "Gioca"),
        ("Use your arrow keys or swipe to combine similar Doges and score points! ",
         "Frecce o swipe per unire Doge uguali e fare punti! "),
        ("Unlock all 11 doges to win!", "Sblocca tutti gli 11 doge per vincere!"),
        ("nobilta", "nobiltà"),
        ("Schulte Grid - Mental Training Game", "Griglia Schulte - Allenamento mentale"),
        ("&copy; 2048 Hub - All rights reserved.", "&copy; 2048 Hub - Tutti i diritti riservati."),
        ("NEW GAME", "NUOVA PARTITA"),
        ("Settings", "Impostazioni"),
        ("<strong class=\"important\">Tile Legend:</strong>", "<strong class=\"important\">Legenda tessere:</strong>"),
        ("Guess the 8-character equation in 6 tries", "Indovina l'equazione di 8 caratteri in 6 tentativi"),
        ("Classic 9×9 number puzzle", "Puzzle numerico classico 9×9"),
        ("Cross-sum number puzzle · Easy to Expert", "Puzzle di somme incrociate · Da Facile a Esperto"),
        ("Cross-sum number puzzle", "Puzzle di somme incrociate"),
        ("Difficulty", "Difficoltà"),
        (">Easy<", ">Facile<"),
        (">Normal<", ">Normale<"),
        (">Medium<", ">Medio<"),
        (">Hard<", ">Difficile<"),
        (">Expert<", ">Esperto<"),
        ("New Puzzle", "Nuovo puzzle"),
        ("Reveal", "Rivela"),
        (">Notes<", ">Note<"),
        ("Erase", "Cancella"),
        ("Undo", "Annulla"),
        ("Hint", "Suggerimento"),
        ("Check", "Controlla"),
        ('data-msg-invalid="Not a valid equation"', 'data-msg-invalid="Equazione non valida"'),
        ('data-msg-win="You solved it!"', 'data-msg-win="Risolto!"'),
        ('data-msg-lose="Out of tries. Answer:"', 'data-msg-lose="Tentativi esauriti. Risposta:"'),
        ('data-msg-time="Time"', 'data-msg-time="Tempo"'),
        ('data-msg-enter="Enter"', 'data-msg-enter="Invio"'),
        ('data-msg-back="Back"', 'data-msg-back="Cancella"'),
        ("Professional version:", "Versione professionale:"),
        ('href="https://nerdle.pro/"', 'href="https://nerdle.pro/it/"'),
        ('href="https://sudokux.pro/"', 'href="https://sudokux.pro/it/"'),
        ('href="https://kakuro.pro/"', 'href="https://kakuro.pro/it/"'),
        ('href="https://schultetable.pro/"', 'href="https://schultetable.pro/it/"'),
        ('data-msg-win="Puzzle complete!"', 'data-msg-win="Puzzle completato!"'),
        ('data-msg-ok="Looking good"', 'data-msg-ok="Tutto ok"'),
        ('data-msg-errors="Conflicts found"', 'data-msg-errors="Ci sono conflitti"'),
        ('data-msg-errors="Conflicts or wrong sums"', 'data-msg-errors="Conflitti o somme errate"'),
        ('data-msg-notes="Notes"', 'data-msg-notes="Note"'),
        ('data-msg-hint-none="No empty cell left"', 'data-msg-hint-none="Nessuna cella vuota"'),
        ("How do you play Nerdle?", "Come si gioca a Nerdle?"),
        ("Is Nerdle free?", "Nerdle è gratis?"),
        ("How do you play Sudoku?", "Come si gioca a Sudoku?"),
        ("Is Sudoku free?", "Sudoku è gratis?"),
        ("How do you play Kakuro?", "Come si gioca a Kakuro?"),
        ("Is Kakuro free?", "Kakuro è gratis?"),
        ("Nerdle on 2048 Hub", "Nerdle su 2048 Hub"),
        ("Sudoku on 2048 Hub", "Sudoku su 2048 Hub"),
        ("Kakuro on 2048 Hub", "Kakuro su 2048 Hub"),
        ("← Home · 2048 Hub", "← Inizio · 2048 Hub"),
        ("Time: 0s", "Tempo: 0s"),
        ("Enter valid 8-character equations (digits and + − × ÷ =). Green means correct place, purple means wrong place, gray means not in the equation.",
         "Inserisci equazioni valide di 8 caratteri (cifre e + − × ÷ =). Verde: posto giusto; viola: presente ma altrove; grigio: assente."),
        ("Fill the 9×9 grid so every row, column, and 3×3 box contains the digits 1–9 exactly once. Use notes, hints, and check as needed.",
         "Riempi la griglia 9×9 così che ogni riga, colonna e blocco 3×3 contenga le cifre 1–9 una sola volta."),
        ("Fill white cells with digits 1–9 so each across/down run matches its clue sum. Digits never repeat inside a run. Use pencil notes and undo on tougher Expert grids.",
         "Riempi le celle bianche con 1–9 affinché ogni somma corrisponda. Niente cifre ripetute nella stessa serie. Usa note e annulla sulle griglie Esperto."),
        ("Fill white cells with digits 1–9 so each across/down run matches its clue sum. Digits never repeat inside a run.",
         "Riempi le celle bianche con 1–9 affinché ogni somma corrisponda. Niente cifre ripetute nella stessa serie."),
        ("Yes. Play in the browser on 2048 Hub.", "Sì. Gioca nel browser su 2048 Hub."),
        ("Guess the hidden 8-character math equation in six tries. Free Wordle-style number puzzle on 2048 Hub.",
         "Indovina l'equazione matematica nascosta di 8 caratteri in sei tentativi. Puzzle gratis su 2048 Hub."),
        ("Classic 9×9 Sudoku with Easy, Medium, and Hard puzzles, pencil notes, hints, and a timer. Free on 2048 Hub.",
         "Sudoku 9×9 classico con Facile, Medio e Difficile, note, suggerimenti e timer. Gratis su 2048 Hub."),
        ("Cross-sum Kakuro with Easy, Medium, Hard, and Expert boards, pencil notes, undo, and hints. Free on 2048 Hub.",
         "Kakuro a somme incrociate con Facile, Medio, Difficile ed Esperto, note, annulla e suggerimenti. Gratis su 2048 Hub."),
        ("Cross-sum Kakuro puzzles with Easy, Medium, and Hard boards. Fill runs so sums match without repeating 1–9. Free on 2048 Hub.",
         "Kakuro a somme incrociate con tabelloni Facile, Medio e Difficile. Gratis su 2048 Hub."),
        ('"name": "Home"', '"name": "Inizio"'),
    ],
}
COMMON_REPLACEMENTS.update(COMMON_REPLACEMENTS_WAVE)

CLASSIC_2048_SECTION = {
    "es": """<section class="game-explanation">
      <h2>2048 puro: sin anuncios ni distracciones</h2>
      <p>
        <strong class="important">Cómo jugar:</strong> Usa las <strong>flechas</strong> para mover las fichas. Si dos fichas con el mismo número se tocan, <strong>¡se fusionan!</strong>
      </p>
      <p>
        <strong>Objetivo:</strong> ¡Llega a la <strong>ficha 2048</strong> y más allá! Un puzzle adictivo que pone a prueba tu estrategia.
      </p>
      <p>
        <strong>Por qué 2048 Hub:</strong> Experiencia <strong>sin anuncios</strong> y <strong>totalmente inmersiva</strong>. Sin pop-ups ni banners: solo el juego.
      </p>
    </section>""",
    "fr": """<section class="game-explanation">
      <h2>2048 pur : sans pub ni distraction</h2>
      <p>
        <strong class="important">Comment jouer :</strong> Utilisez les <strong>flèches</strong> pour déplacer les tuiles. Deux tuiles identiques <strong>fusionnent</strong> au contact !
      </p>
      <p>
        <strong>Objectif :</strong> Atteignez la <strong>tuile 2048</strong> et au-delà ! Un puzzle addictif pour votre stratégie.
      </p>
      <p>
        <strong>Pourquoi 2048 Hub :</strong> Jeu <strong>sans publicité</strong> et <strong>immersif</strong>. Pas de pop-ups ni bannières.
      </p>
    </section>""",
    "it": """<section class="game-explanation">
      <h2>2048 puro: niente pubblicità</h2>
      <p>
        <strong class="important">Come giocare:</strong> Usa le <strong>frecce</strong> per spostare le tessere. Due tessere uguali <strong>si uniscono</strong> al contatto!
      </p>
      <p>
        <strong>Obiettivo:</strong> Raggiungi la <strong>tessera 2048</strong> e oltre! Un puzzle che mette alla prova la strategia.
      </p>
      <p>
        <strong>Perché 2048 Hub:</strong> Esperienza <strong>senza annunci</strong> e <strong>immersiva</strong>. Niente pop-up o banner.
      </p>
    </section>""",
}
CLASSIC_2048_SECTION.update(CLASSIC_2048_SECTION_WAVE)

COUCH_2048_BLOCK = {
    "es": """<h2>Cómo jugar:</h2>
                <ul>
                    <li>⭐️ Arrastra las piezas</li>
                    <li>⭐️ Apila las del mismo número</li>
                    <li>⭐️ Llega a 2048 para ganar</li>
                    <li>⭐️ ¡Disfruta del triunfo! <small>(opcional pero recomendado)</small></li>
                </ul>""",
    "fr": """<h2>Comment jouer :</h2>
                <ul>
                    <li>⭐️ Glissez les pièces</li>
                    <li>⭐️ Empilez les mêmes nombres</li>
                    <li>⭐️ Atteignez 2048 pour gagner</li>
                    <li>⭐️ Savourez la victoire ! <small>(optionnel)</small></li>
                </ul>""",
    "it": """<h2>Come giocare:</h2>
                <ul>
                    <li>⭐️ Trascina le tessere</li>
                    <li>⭐️ Impila quelle con lo stesso numero</li>
                    <li>⭐️ Raggiungi 2048 per vincere</li>
                    <li>⭐️ Goditi la vittoria! <small>(opzionale)</small></li>
                </ul>""",
}
COUCH_2048_BLOCK.update(COUCH_2048_BLOCK_WAVE)

BYD_JS_EXTRA = {
    "es": {
        '"%restart-button"       : "Jugar de nuevo"': '"%restart-button"       : "Nueva partida"',
        "BYD Car Images": "Imágenes de coches BYD",
        "BYD Car Tiles:</strong>": "Fichas BYD:</strong>",
        "I scored": "He marcado",
    },
    "fr": {
        '"%restart-button"       : "Rejouer"': '"%restart-button"       : "Nouvelle partie"',
        "BYD Car Images": "Images BYD",
        "BYD Car Tiles:</strong>": "Tuiles BYD :</strong>",
        "I scored": "J'ai marqué",
    },
    "it": {
        '"%restart-button"       : "Gioca ancora"': '"%restart-button"       : "Nuova partida"',
        "BYD Car Images": "Immagini BYD",
        "BYD Car Tiles:</strong>": "Tessere BYD:</strong>",
        "I scored": "Ho segnato",
    },
}
BYD_JS_EXTRA.update(BYD_JS_EXTRA_WAVE)


def patch_game_html(html: str, locale: str, slug: str = "") -> str:
    expl = HTML_EXPLANATION[locale]
    extra = PATCH_TAILS.get(locale)
    if extra:
        cats = expl + extra["cats"]
        merge_tail = extra["merge"]
        minecraft = f'{expl}{extra["minecraft"]}'
        byd = f'{expl}{extra["byd"]}'
        cup = f'{expl}{extra["cup"]}'
        taylor_h2 = extra["taylor_h2"]
        aria = extra["aria"]
        if slug == "2048-cats":
            html = re.sub(
                r'<p class="game-explanation">\s*.*?</p>',
                f'<p class="game-explanation">\n      {cats}\n    </p>',
                html,
                count=1,
                flags=re.DOTALL,
            )
        else:
            html = re.sub(
                r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles\. When two tiles with the same cat rank touch, they <strong>merge into one!</strong>',
                cats,
                html,
            )
            html = re.sub(
                r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles\. When two tiles with the same number touch, they <strong>merge into one!</strong>',
                expl + merge_tail,
                html,
            )
        html = re.sub(
            r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> or swipe to combine similar Minecraft blocks and score points!',
            minecraft,
            html,
        )
        html = re.sub(
            r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles\. When two\s+tiles with the same symbol touch, they <strong>get promoted!</strong> Merge BYD cars to unlock your dream car!',
            byd,
            html,
            flags=re.DOTALL,
        )
        html = re.sub(
            r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles\. When two\s+tiles with the same symbol touch, they <strong>get promoted!</strong>',
            cup,
            html,
            flags=re.DOTALL,
        )
        if "Pure 2048 Experience" in html:
            html = re.sub(
                r'<section class="game-explanation">.*?</section>',
                CLASSIC_2048_SECTION[locale],
                html,
                count=1,
                flags=re.DOTALL,
            )
        if "<h2>How to play:</h2>" in html:
            html = re.sub(
                r'<h2>How to play:</h2>\s*<ul>.*?</ul>',
                COUCH_2048_BLOCK[locale],
                html,
                count=1,
                flags=re.DOTALL,
            )
        html = html.replace("<h2>How to Play Taylor Swift 2048</h2>", f"<h2>{taylor_h2}</h2>")
        html = html.replace('aria-label="How to play instructions"', aria)
        return html
    cats = {
        "es": f'{expl}Si dos gatos del mismo rango se tocan, <strong>¡se fusionan!</strong>',
        "fr": f'{expl}Deux chats du même rang <strong>fusionnent</strong> au contact !',
        "it": f'{expl}Due gatti dello stesso rango <strong>si uniscono</strong> al contatto!',
    }[locale]
    if slug == "2048-cats":
        html = re.sub(
            r'<p class="game-explanation">\s*.*?</p>',
            f'<p class="game-explanation">\n      {cats}\n    </p>',
            html,
            count=1,
            flags=re.DOTALL,
        )
        return html
    html = re.sub(
        r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles\. When two tiles with the same cat rank touch, they <strong>merge into one!</strong>',
        cats,
        html,
    )
    merge_tail = {
        "es": "Si dos fichas iguales se tocan, <strong>¡se fusionan!</strong>",
        "fr": "Deux tuiles identiques <strong>fusionnent</strong> au contact !",
        "it": "Due tessere uguali <strong>si uniscono</strong> al contatto!",
    }[locale]
    html = re.sub(
        r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles\. When two tiles with the same number touch, they <strong>merge into one!</strong>',
        expl + merge_tail,
        html,
    )
    html = re.sub(
        r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> or swipe to combine similar Minecraft blocks and score points!',
        {
            "es": "<strong class=\"important\">Cómo jugar:</strong> Usa <strong>flechas</strong> o desliza para combinar bloques Minecraft y sumar puntos.",
            "fr": "<strong class=\"important\">Comment jouer :</strong> Flèches ou glisser pour fusionner les blocs Minecraft et marquer des points.",
            "it": "<strong class=\"important\">Come giocare:</strong> Frecce o swipe per unire blocchi Minecraft e fare punti.",
        }[locale],
        html,
    )
    byd = {
        "es": f'{expl}Si dos fichas con el mismo símbolo se tocan, <strong>¡suben de nivel!</strong> ¡Combina coches BYD y desbloquea tu auto soñado!',
        "fr": f'{expl}Deux tuiles identiques <strong>fusionnent</strong> ! Fusionnez les BYD pour débloquer votre voiture de rêve !',
        "it": f'{expl}Due tessere uguali <strong>si uniscono</strong>! Unisci le BYD e sblocca l\'auto dei sogni!',
    }[locale]
    html = re.sub(
        r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles\. When two\s+tiles with the same symbol touch, they <strong>get promoted!</strong> Merge BYD cars to unlock your dream car!',
        byd,
        html,
        flags=re.DOTALL,
    )
    cup = {
        "es": f'{expl}Si dos fichas con el mismo símbolo se tocan, <strong>¡suben de nivel!</strong>',
        "fr": f'{expl}Deux tuiles identiques <strong>fusionnent</strong> !',
        "it": f'{expl}Due tessere uguali <strong>si uniscono</strong>!',
    }[locale]
    html = re.sub(
        r'<strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles\. When two\s+tiles with the same symbol touch, they <strong>get promoted!</strong>',
        cup,
        html,
        flags=re.DOTALL,
    )
    if "Pure 2048 Experience" in html:
        html = re.sub(
            r'<section class="game-explanation">.*?</section>',
            CLASSIC_2048_SECTION[locale],
            html,
            count=1,
            flags=re.DOTALL,
        )
    if "<h2>How to play:</h2>" in html:
        html = re.sub(
            r'<h2>How to play:</h2>\s*<ul>.*?</ul>',
            COUCH_2048_BLOCK[locale],
            html,
            count=1,
            flags=re.DOTALL,
        )
    taylor_h2 = {
        "es": "Cómo jugar a Taylor Swift 2048",
        "fr": "Comment jouer à Taylor Swift 2048",
        "it": "Come giocare a Taylor Swift 2048",
    }[locale]
    html = html.replace("<h2>How to Play Taylor Swift 2048</h2>", f"<h2>{taylor_h2}</h2>")
    html = html.replace('aria-label="How to play instructions"', {
        "es": 'aria-label="Instrucciones de juego"',
        "fr": 'aria-label="Instructions de jeu"',
        "it": 'aria-label="Istruzioni di gioco"',
    }[locale])
    return html


def patch_byd_localization(path: Path, locale: str) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in BYD_JS_EXTRA[locale].items():
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def patch_localization_explanations(path: Path, locale: str) -> None:
    text = path.read_text(encoding="utf-8")
    expl = EXPLANATION[locale]
    span = _find_locale_block(text, locale)
    if not span:
        return
    start, end = span
    block = text[start:end]
    if "How to play" not in block:
        return
    block = re.sub(
        r'("%game-explanation"\s*:\s*")(?:[^"\\]|\\.)*(")',
        rf"\1{expl}\2",
        block,
        count=1,
    )
    text = text[:start] + block + text[end:]
    path.write_text(text, encoding="utf-8")


HREFLANG_LINKS = """  <link rel="alternate" hreflang="en" href="{en}">
  <link rel="alternate" hreflang="ja" href="{ja}">
  <link rel="alternate" hreflang="es" href="{es}">
  <link rel="alternate" hreflang="fr" href="{fr}">
  <link rel="alternate" hreflang="it" href="{it}">
  <link rel="alternate" hreflang="x-default" href="{en}">"""


def copy_slug(slug: str, locale: str) -> None:
    src = ROOT / slug
    dst = ROOT / locale / slug
    if not src.is_dir():
        return
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("node_modules", ".git"))


def apply_replacements(text: str, locale: str) -> str:
    for old, new in COMMON_REPLACEMENTS[locale]:
        text = text.replace(old, new)
    return text


def patch_index_meta(html: str, slug: str, locale: str) -> str:
    meta_map = GAME_META_BY_LOCALE[locale]
    title = desc = None
    if slug in meta_map:
        title, desc = meta_map[slug]
    canon = f"{SITE}/{locale}/{slug}/"
    lang = html_lang(locale)

    if title:
        html = re.sub(r"<title>[^<]*</title>", f"<title>{title}</title>", html, count=1)
    if desc and re.search(r'<meta name="description"', html):
        html = re.sub(
            r'<meta name="description"[^>]*>',
            f'<meta name="description" content="{desc}">',
            html,
            count=1,
        )
    html = re.sub(r'<link[^>]*hreflang="[^"]*"[^>]*>\s*', "", html)
    html = re.sub(r'<html[^>]*>', f'<html lang="{lang}">', html, count=1)
    html = re.sub(r"<html>", f'<html lang="{lang}">', html, count=1)
    if 'rel="canonical"' in html:
        html = re.sub(r'<link rel="canonical" href="[^"]*"', f'<link rel="canonical" href="{canon}"', html, count=1)
    else:
        html = html.replace("<head>", f'<head>\n  <link rel="canonical" href="{canon}">', 1)
    links = render_hreflang(game_hreflang_urls(slug), "  ")
    html = html.replace("<head>", f"<head>\n{links}", 1)
    html = re.sub(r'property="og:url" content="[^"]*"', f'property="og:url" content="{canon}"', html, count=1)
    html = html.replace(f'"item": "{SITE}/"', f'"item": "{SITE}/{locale}/"')
    html = html.replace(f'"item": "{SITE}/{slug}/"', f'"item": "{canon}"')
    html = html.replace(f'"url": "{SITE}/{slug}/"', f'"url": "{canon}"')
    html = re.sub(
        r'(?:name|property)="twitter:url" content="[^"]*"',
        f'property="twitter:url" content="{canon}"',
        html,
        count=1,
    )
    if title:
        html = re.sub(r'property="og:title" content="[^"]*"', f'property="og:title" content="{title}"', html, count=1)
    if desc:
        html = re.sub(r'property="og:description" content="[^"]*"', f'property="og:description" content="{desc}"', html, count=1)
    # Support both name= and property= twitter meta (some shells use property=).
    html = re.sub(
        r'(?:name|property)="twitter:title" content="[^"]*"',
        f'name="twitter:title" content="{title}"' if title else r'name="twitter:title" content="\g<0>"',
        html,
        count=1,
    ) if title else html
    if desc:
        html = re.sub(
            r'(?:name|property)="twitter:description"\s*content="[^"]*"',
            f'name="twitter:description" content="{desc}"',
            html,
            count=1,
        )
    if desc:
        html = re.sub(
            r'(?:name|property)="twitter:description"\s*\n\s*content="[^"]*"',
            f'name="twitter:description" content="{desc}"',
            html,
            count=1,
        )
    og_locale = OG_LOCALE[locale]
    if 'property="og:locale"' not in html:
        html = html.replace("<head>", f'<head>\n  <meta property="og:locale" content="{og_locale}">', 1)
    else:
        html = re.sub(r'property="og:locale" content="[^"]*"', f'property="og:locale" content="{og_locale}"', html, count=1)
    return html


def inject_hub_bar(html: str, title: str, locale: str = "en") -> str:
    hub_home = f"{SITE}/"
    hub_aria = "Back to 2048 Hub"
    try:
        from locale_wave2 import HUB_META, LOCALES

        if locale in LOCALES:
            m = HUB_META[locale]
            hub_home = f"{SITE}/{locale}/"
            hub_aria = m.get("hub_bar_aria", hub_aria)
    except ImportError:
        pass
    extra = f' data-hub-home="{hub_home}" data-hub-back-aria="{hub_aria}"'
    if "hub-bar.js" in html:
        html = html.replace("../../../hub-bar.js", "../../hub-bar.js")
        if "data-hub-home=" not in html:
            html = re.sub(
                r'(<script[^>]*src="[^"]*hub-bar\.js"[^>]*)>',
                rf"\1{extra}>",
                html,
                count=1,
            )
        return html
    tag = f'<script src="../../hub-bar.js" data-hub-title="{title}"{extra} defer></script>\n'
    if "</body>" in html:
        return html.replace("</body>", tag + "</body>", 1)
    return html


def patch_localization(path: Path, slug: str, locale: str) -> None:
    text = path.read_text(encoding="utf-8")
    intro = LOCALE_INTRO[locale].get(slug, LOCALE_INTRO[locale]["default"])
    expl = EXPLANATION[locale]

    loc_span = _find_locale_block(text, locale)
    if loc_span:
        start, end = loc_span
        block = text[start:end]
        if locale == "es" and "Cómo jugar" not in block and "How to play" in block:
            text = text[:start] + text[end:]
            loc_span = None
        elif locale == "fr" and "Comment jouer" not in block and "How to play" in block:
            text = text[:start] + text[end:]
            loc_span = None
        elif locale == "it" and "Come giocare" not in block and "How to play" in block:
            text = text[:start] + text[end:]
            loc_span = None
        elif locale in HOW_TO_MARK and HOW_TO_MARK[locale] not in block and "How to play" in block:
            text = text[:start] + text[end:]
            loc_span = None
    if not loc_span:
        en_span = _find_locale_block(text, "en")
        if not en_span:
            return
        start, end = en_span
        en_block = text[start:end]
        loc_block = en_block.replace('"en":', f'"{locale}":', 1)
        loc_block = _ui_patch(loc_block, locale, intro, expl)
        text = text[:end] + ",\n" + loc_block + text[end:]

    text = re.sub(r'String\.locale\s*=\s*"[^"]+"', f'String.locale = "{locale}"', text)
    text = re.sub(r'String\.defaultLocale\s*=\s*"[^"]+"', f'String.defaultLocale = "{locale}"', text)
    path.write_text(text, encoding="utf-8")


def _find_locale_block(text: str, locale: str) -> tuple[int, int] | None:
    m = re.search(rf'["\']{locale}["\']\s*:\s*\{{', text)
    if not m:
        return None
    start = m.start()
    depth = 0
    i = m.end() - 1
    while i < len(text):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return start, i + 1
        i += 1
    return None


def _ui_patch(block: str, locale: str, intro: str, expl: str) -> str:
    block = re.sub(
        r'"%game-intro"\s*:\s*"(?:[^"\\]|\\.)*"',
        f'"%game-intro"           : "{intro}"',
        block,
        count=1,
    )
    if locale in UI_PAIRS:
        pairs = UI_PAIRS[locale]
    else:
        pairs = {
        "es": [
            ('"%restart-button"       : "New Game"', '"%restart-button"       : "Nueva partida"'),
            ('"%restart-button"       : "Play Again"', '"%restart-button"       : "Jugar de nuevo"'),
            ('"%keep-playing-button"  : "Keep going"', '"%keep-playing-button"  : "Seguir"'),
            ('"%retry-button"         : "Retry"', '"%retry-button"         : "Reintentar"'),
            ('"%game-won"             : "You win!"', '"%game-won"             : "¡Ganaste!"'),
            ('"%game-over"            : "Game over!"', '"%game-over"            : "¡Fin del juego!"'),
        ],
        "fr": [
            ('"%restart-button"       : "New Game"', '"%restart-button"       : "Nouvelle partie"'),
            ('"%restart-button"       : "Play Again"', '"%restart-button"       : "Rejouer"'),
            ('"%keep-playing-button"  : "Keep going"', '"%keep-playing-button"  : "Continuer"'),
            ('"%retry-button"         : "Retry"', '"%retry-button"         : "Réessayer"'),
            ('"%game-won"             : "You win!"', '"%game-won"             : "Victoire !"'),
            ('"%game-over"            : "Game over!"', '"%game-over"            : "Partie terminée !"'),
        ],
        "it": [
            ('"%restart-button"       : "New Game"', '"%restart-button"       : "Nuova partita"'),
            ('"%restart-button"       : "Play Again"', '"%restart-button"       : "Gioca ancora"'),
            ('"%keep-playing-button"  : "Keep going"', '"%keep-playing-button"  : "Continua"'),
            ('"%retry-button"         : "Retry"', '"%retry-button"         : "Riprova"'),
            ('"%game-won"             : "You win!"', '"%game-won"             : "Hai vinto!"'),
            ('"%game-over"            : "Game over!"', '"%game-over"            : "Fine partita!"'),
        ],
    }[locale]
    for o, n in pairs:
        block = block.replace(o, n)
    block = re.sub(
        r'("%game-explanation"\s*:\s*")(?:[^"\\]|\\.)*(")',
        rf"\1{expl}\2",
        block,
        count=1,
    )
    return block


_FAQ_PLAY = {
    "pt": "Como se joga?",
    "de": "Wie spielt man?",
    "tr": "Nasıl oynanır?",
    "ko": "어떻게 하나요?",
}
_FAQ_FREE_Q = {
    "pt": "É grátis?",
    "de": "Ist es kostenlos?",
    "tr": "Ücretsiz mi?",
    "ko": "무료인가요?",
}
_FAQ_FREE_A = {
    "pt": "Sim. No navegador, sem download, sem conta e sem anúncios.",
    "de": "Ja. Im Browser, ohne Download, ohne Konto und ohne Werbung.",
    "tr": "Evet. Tarayıcıda, indirme yok, hesap yok, reklam yok.",
    "ko": "네. 브라우저에서 설치 없이, 계정 없이, 광고 없이 플레이합니다.",
}
_RELATED = {
    "pt": ("Mais no 2048 Hub", "Como ganhar no 2048", "Todos os guias"),
    "de": ("Mehr auf 2048 Hub", "2048 gewinnen", "Alle Anleitungen"),
    "tr": ("2048 Hub'da diğerleri", "2048 nasıl kazanılır", "Tüm rehberler"),
    "ko": ("2048 Hub의 다른 글", "2048에서 이기는 법", "모든 공략"),
}


def _short_faq_question(locale: str, question: str) -> str | None:
    if re.match(r"^Is\b", question) or re.search(r"\b(free|download)\b", question, re.I):
        return _FAQ_FREE_Q[locale]
    if re.match(r"^(How|What|Does|Can)\b", question):
        return _FAQ_PLAY[locale]
    return None


def localize_short_faq(html: str, locale: str) -> str:
    """Short FAQ prompts and the classic related-links row, matching es/fr/it."""
    if locale not in _FAQ_PLAY:
        return html

    def repl(m: re.Match) -> str:
        new = _short_faq_question(locale, m.group(2))
        if not new:
            return m.group(0)
        return m.group(1) + new + m.group(3)

    html = re.sub(r"(<h4[^>]*>)([^<]*)(</h4>)", repl, html)
    html = re.sub(r'("name": ")((?:How|Is|What|Does|Can)\b[^"]*)(")', repl, html)
    html = re.sub(
        r'(<p style="margin:0 0 8px;">)Yes\.[^<]*(</p>)',
        lambda m: m.group(1) + _FAQ_FREE_A[locale] + m.group(2),
        html,
    )
    html = re.sub(
        r'("text": ")Yes\.[^"]*(")',
        lambda m: m.group(1) + _FAQ_FREE_A[locale] + m.group(2),
        html,
    )
    if "Related on 2048 Hub" in html:
        heading, howto, all_guides = _RELATED[locale]
        html = html.replace("Related on 2048 Hub", heading)
        html = html.replace(
            'href="https://2048hub.com/guides/how-to-beat-2048/">How to Beat 2048',
            f'href="{SITE}/{locale}/guides/how-to-beat-2048/">{howto}',
        )
        html = html.replace(
            'href="https://2048hub.com/2048-cupcakes/">2048 Cupcakes',
            f'href="{SITE}/{locale}/2048-cupcakes/">2048 Cupcakes',
        )
        html = html.replace(
            'href="https://2048hub.com/hex-2048/">Hex 2048',
            f'href="{SITE}/{locale}/hex-2048/">Hex 2048',
        )
        html = html.replace(
            'href="https://2048hub.com/guides/">All guides',
            f'href="{SITE}/{locale}/guides/">{all_guides}',
        )
    return html


def process_slug(slug: str, locale: str) -> None:
    d = ROOT / locale / slug
    if not d.is_dir():
        return
    meta_map = GAME_META_BY_LOCALE[locale]
    title = meta_map.get(slug, (slug, ""))[0].split("|")[0].strip()

    # Puzzle engines keep English identifiers; UI strings live in index.html.
    skip_js_rewrite = slug in {"nerdle", "sudoku", "kakuro"}

    for path in d.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".html", ".js", ".css", ".htm"}:
            continue
        if skip_js_rewrite and path.name == "game.js":
            continue
        if path.name == "phaser.js":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        orig = text
        text = apply_replacements(text, locale)
        text = text.replace(
            'href="https://2048hub.com/">←',
            f'href="{SITE}/{locale}/">←',
        )
        if path.name == "index.html":
            text = patch_game_html(text, locale, slug)
            try:
                from locale_wave2_shells import apply_wave2_game_shell

                text = apply_wave2_game_shell(text, locale, slug)
            except ImportError:
                pass
            text = patch_index_meta(text, slug, locale)
            text = localize_short_faq(text, locale)
            text = inject_hub_bar(text, title, locale)
            path.write_text(text, encoding="utf-8")
            continue
        if path.name == "localization.js":
            patch_localization(path, slug, locale)
            continue
        text = text.replace("../../../hub-bar.js", "../../hub-bar.js")
        text = text.replace("../hub-bar.js", "../../hub-bar.js")
        text = text.replace("../../../favicon.svg", "../../favicon.svg")
        text = text.replace("../favicon.svg", "../../favicon.svg")
        text = text.replace('href="../favicon', 'href="../../favicon')
        if text != orig:
            path.write_text(text, encoding="utf-8")

    for loc_path in (d / "js" / "localization.js", d / "localization.js"):
        if loc_path.is_file():
            patch_localization(loc_path, slug, locale)
            patch_localization_explanations(loc_path, locale)
            if slug == "byd-cars":
                patch_byd_localization(loc_path, locale)


def main() -> None:
    do_copy = "--copy" in sys.argv
    locales = LOCALES
    for arg in sys.argv:
        if arg.startswith("--only="):
            locales = tuple(part for part in arg.split("=", 1)[1].split(",") if part)
    slugs = game_slugs()
    for locale in locales:
        (ROOT / locale).mkdir(exist_ok=True)
        print(f"=== {locale} ===")
        for slug in slugs:
            if do_copy:
                copy_slug(slug, locale)
                print(f"  copied {slug}")
            process_slug(slug, locale)
    print("locale sync complete:", ", ".join(locales))


if __name__ == "__main__":
    main()
