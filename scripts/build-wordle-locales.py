#!/usr/bin/env python3
"""Write localized Wordle pages and add homepage cards for every hub language."""
from __future__ import annotations

import json
import re
from pathlib import Path

from hub_lang import SITE, html_lang, render_hreflang, game_hreflang_urls

ROOT = Path(__file__).resolve().parents[1]
LOCALES = ("ja", "es", "fr", "it", "pt", "de", "tr", "ko")

# UI and page copy. The daily answer stays an English five-letter word.
COPY = {
    "ja": {
        "title": "Wordle | 2048 Hub",
        "desc": "ブラウザで毎日の5文字英単語パズル。6回以内に当て、色のヒント、ハードモード、成績、練習モード付き。",
        "schema": "毎日の5文字英単語パズル。6回の推測、色のヒント、ハードモード、成績。2048 Hubで無料。",
        "help": "遊び方",
        "stats": "成績",
        "settings": "設定",
        "mode": "ゲームモード",
        "daily": "デイリー",
        "practice": "練習",
        "board": "推測ボード",
        "keyboard": "キーボード",
        "share": "シェア",
        "close": "閉じる",
        "helpTitle": "遊び方",
        "helpLead": "6回以内に単語を当てます。推測は実在する5文字の英単語です。タイルの色で近さがわかります。",
        "helpGreen": "W は単語に含まれ、位置も合っています。",
        "helpYellow": "I は単語に含まれますが、位置が違います。",
        "helpGray": "G はどの位置にもありません。",
        "helpNote": "毎日 UTC 0時に新しい問題が出ます。練習モードは別の単語で、デイリーの連続記録には影響しません。答えは英語の5文字です。",
        "statsTitle": "成績",
        "dist": "推測回数の分布",
        "settingsTitle": "設定",
        "hard": "ハードモード",
        "hardNote": "出たヒントは次の推測でも使います。最初の推測より前だけ切り替えできます。",
        "contrast": "ハイコントラスト",
        "contrastNote": "緑と黄の代わりにオレンジと青を使います。",
        "theme": "テーマ",
        "system": "システム",
        "dark": "ダーク",
        "light": "ライト",
        "aboutTitle": "2048 HubのWordle",
        "about": "6回以内に5文字の英単語を当てます。毎日新しい問題があり、練習モードはデイリーの連続記録を変えません。これは2048 Hubの独立したゲームで、The New York Timesとは関係ありません。",
        "faq": "FAQ",
        "q1": "Wordleの遊び方は？",
        "a1": "6回以内に5文字の英単語を当てます。緑は位置が正しい、黄は単語にあるが位置が違う、灰は単語にない、という意味です。",
        "q2": "ハードモードとは？",
        "a2": "ハードモードでは、それまでのヒントを次の推測でも使います。緑の文字は同じ位置に残し、黄の文字は再び使います。",
        "q3": "公式のWordleですか？",
        "a3": "いいえ。2048 Hubの独立した毎日の単語パズルで、The New York Timesとは関係ありません。",
        "home": "ホーム",
        "homeLink": "← ホーム · 2048 Hub",
        "card": "毎日の5文字単語パズル",
        "i18n": {
            "daily": "デイリー",
            "practice": "練習",
            "hard": "ハード",
            "dailyMeta": "デイリー #{n}",
            "practiceMeta": "練習",
            "correct": "位置が正しい",
            "present": "単語にあるが位置が違う",
            "absent": "単語にない",
            "empty": "空",
            "enter": "決定",
            "backspace": "削除",
            "nextPuzzle": "次のデイリーまで {time}",
            "wins": ["天才", "見事", "さすが", "すばらしい", "いいね", "ぎりぎり"],
            "solved": "クリア",
            "wordWas": "答えは {word}",
            "newPractice": "新しい練習",
            "played": "プレイ数",
            "winPct": "勝率",
            "streak": "連続",
            "maxStreak": "最長連続",
            "copied": "結果をコピーしました",
            "copyFailed": "コピーできませんでした。",
            "notEnough": "文字が足りません",
            "notInList": "単語リストにありません",
            "greenLock": "{n}文字目は {letter} です",
            "needOne": "推測に {letter} が必要です",
            "needMany": "推測に {letter} が {n} 個必要です",
        },
    },
    "es": {
        "title": "Wordle | 2048 Hub",
        "desc": "Juega un puzzle diario de palabras en inglés de cinco letras. Seis intentos, pistas de color, modo difícil, estadísticas y práctica.",
        "schema": "Puzzle diario de palabras inglesas de cinco letras, con seis intentos, pistas de color, modo difícil y estadísticas. Gratis en 2048 Hub.",
        "help": "Cómo jugar",
        "stats": "Estadísticas",
        "settings": "Ajustes",
        "mode": "Modo de juego",
        "daily": "Diario",
        "practice": "Práctica",
        "board": "Tablero",
        "keyboard": "Teclado",
        "share": "Compartir",
        "close": "Cerrar",
        "helpTitle": "Cómo jugar",
        "helpLead": "Adivina la palabra en 6 intentos. Cada intento debe ser una palabra inglesa válida de 5 letras. El color de las casillas indica lo cerca que estás.",
        "helpGreen": "W está en la palabra y en el lugar correcto.",
        "helpYellow": "I está en la palabra, pero en otro lugar.",
        "helpGray": "G no está en la palabra.",
        "helpNote": "Hay un puzzle nuevo cada día a medianoche UTC. La práctica usa otra palabra y no cambia tu racha diaria. La respuesta es una palabra inglesa de cinco letras.",
        "statsTitle": "Estadísticas",
        "dist": "Distribución de intentos",
        "settingsTitle": "Ajustes",
        "hard": "Modo difícil",
        "hardNote": "Las pistas reveladas deben usarse en los siguientes intentos. Solo se puede cambiar antes del primer intento.",
        "contrast": "Alto contraste",
        "contrastNote": "Usa naranja y azul en lugar de verde y amarillo.",
        "theme": "Tema",
        "system": "Sistema",
        "dark": "Oscuro",
        "light": "Claro",
        "aboutTitle": "Wordle en 2048 Hub",
        "about": "Adivina una palabra inglesa de cinco letras en seis intentos. Hay un puzzle nuevo cada día, y la práctica permite jugar otra palabra sin cambiar la racha diaria. Es un juego independiente de 2048 Hub y no está afiliado a The New York Times.",
        "faq": "Preguntas",
        "q1": "¿Cómo se juega a Wordle?",
        "a1": "Adivina una palabra inglesa de cinco letras en seis intentos. Verde significa lugar correcto, amarillo significa que la letra está en la palabra pero en otro lugar, y gris significa que no está.",
        "q2": "¿Qué es el modo difícil?",
        "a2": "En el modo difícil hay que usar todas las pistas anteriores. Las letras verdes se quedan en su sitio y las amarillas deben volver a aparecer.",
        "q3": "¿Es el Wordle oficial?",
        "a3": "No. Es un puzzle diario independiente en 2048 Hub y no está afiliado a The New York Times.",
        "home": "Inicio",
        "homeLink": "← Inicio · 2048 Hub",
        "card": "Puzzle diario de cinco letras",
        "i18n": {
            "daily": "Diario",
            "practice": "Práctica",
            "hard": "Difícil",
            "dailyMeta": "Diario #{n}",
            "practiceMeta": "Práctica",
            "correct": "correcta",
            "present": "está en la palabra, otro lugar",
            "absent": "no está en la palabra",
            "empty": "Vacío",
            "enter": "Enviar",
            "backspace": "Borrar",
            "nextPuzzle": "Siguiente puzzle diario en {time}",
            "wins": ["Genial", "Magnífico", "Impresionante", "Espléndido", "Bien", "Uf"],
            "solved": "Resuelto",
            "wordWas": "La palabra era {word}",
            "newPractice": "Nueva práctica",
            "played": "Jugadas",
            "winPct": "% victorias",
            "streak": "Racha",
            "maxStreak": "Mejor racha",
            "copied": "Resultado copiado",
            "copyFailed": "No se pudo copiar.",
            "notEnough": "Faltan letras",
            "notInList": "No está en la lista",
            "greenLock": "La letra {n} debe ser {letter}",
            "needOne": "El intento debe contener {letter}",
            "needMany": "El intento debe contener {n} {letter}",
        },
    },
    "fr": {
        "title": "Wordle | 2048 Hub",
        "desc": "Jouez au puzzle quotidien de mots anglais de cinq lettres. Six essais, indices de couleur, mode difficile, statistiques et entraînement.",
        "schema": "Puzzle quotidien de mots anglais de cinq lettres, avec six essais, indices de couleur, mode difficile et statistiques. Gratuit sur 2048 Hub.",
        "help": "Comment jouer",
        "stats": "Statistiques",
        "settings": "Réglages",
        "mode": "Mode de jeu",
        "daily": "Quotidien",
        "practice": "Entraînement",
        "board": "Grille",
        "keyboard": "Clavier",
        "share": "Partager",
        "close": "Fermer",
        "helpTitle": "Comment jouer",
        "helpLead": "Trouvez le mot en 6 essais. Chaque essai doit être un mot anglais valide de 5 lettres. La couleur des cases indique votre progression.",
        "helpGreen": "W est dans le mot et à la bonne place.",
        "helpYellow": "I est dans le mot, mais pas à la bonne place.",
        "helpGray": "G n'est pas dans le mot.",
        "helpNote": "Un nouveau puzzle arrive chaque jour à minuit UTC. L'entraînement propose un autre mot et ne change pas votre série quotidienne. La réponse est un mot anglais de cinq lettres.",
        "statsTitle": "Statistiques",
        "dist": "Répartition des essais",
        "settingsTitle": "Réglages",
        "hard": "Mode difficile",
        "hardNote": "Les indices déjà trouvés doivent être réutilisés. Le mode ne peut être changé qu'avant le premier essai.",
        "contrast": "Contraste élevé",
        "contrastNote": "Utiliser l'orange et le bleu à la place du vert et du jaune.",
        "theme": "Thème",
        "system": "Système",
        "dark": "Sombre",
        "light": "Clair",
        "aboutTitle": "Wordle sur 2048 Hub",
        "about": "Trouvez un mot anglais de cinq lettres en six essais. Un nouveau puzzle arrive chaque jour, et l'entraînement permet de jouer un autre mot sans changer la série quotidienne. C'est un jeu indépendant sur 2048 Hub, sans lien avec The New York Times.",
        "faq": "FAQ",
        "q1": "Comment jouer à Wordle ?",
        "a1": "Trouvez un mot anglais de cinq lettres en six essais. Vert : bonne place. Jaune : la lettre est dans le mot, mais ailleurs. Gris : la lettre n'est pas dans le mot.",
        "q2": "Qu'est-ce que le mode difficile ?",
        "a2": "En mode difficile, tous les indices déjà révélés doivent être réutilisés. Les lettres vertes restent en place et les lettres jaunes doivent réapparaître.",
        "q3": "Est-ce le Wordle officiel ?",
        "a3": "Non. C'est un puzzle quotidien indépendant sur 2048 Hub, sans lien avec The New York Times.",
        "home": "Accueil",
        "homeLink": "← Accueil · 2048 Hub",
        "card": "Puzzle quotidien de cinq lettres",
        "i18n": {
            "daily": "Quotidien",
            "practice": "Entraînement",
            "hard": "Difficile",
            "dailyMeta": "Quotidien #{n}",
            "practiceMeta": "Entraînement",
            "correct": "bonne place",
            "present": "dans le mot, mauvaise place",
            "absent": "absent du mot",
            "empty": "Vide",
            "enter": "Entrée",
            "backspace": "Effacer",
            "nextPuzzle": "Prochain puzzle quotidien dans {time}",
            "wins": ["Génie", "Magnifique", "Impressionnant", "Splendide", "Bien", "Ouf"],
            "solved": "Trouvé",
            "wordWas": "Le mot était {word}",
            "newPractice": "Nouvel entraînement",
            "played": "Parties",
            "winPct": "% victoires",
            "streak": "Série",
            "maxStreak": "Meilleure série",
            "copied": "Résultat copié",
            "copyFailed": "Copie impossible.",
            "notEnough": "Pas assez de lettres",
            "notInList": "Absent de la liste",
            "greenLock": "La lettre {n} doit être {letter}",
            "needOne": "L'essai doit contenir {letter}",
            "needMany": "L'essai doit contenir {n} {letter}",
        },
    },
    "it": {
        "title": "Wordle | 2048 Hub",
        "desc": "Gioca al puzzle quotidiano di parole inglesi di cinque lettere. Sei tentativi, indizi di colore, modalità difficile, statistiche e allenamento.",
        "schema": "Puzzle quotidiano di parole inglesi di cinque lettere, con sei tentativi, indizi di colore, modalità difficile e statistiche. Gratis su 2048 Hub.",
        "help": "Come si gioca",
        "stats": "Statistiche",
        "settings": "Impostazioni",
        "mode": "Modalità di gioco",
        "daily": "Giornaliero",
        "practice": "Allenamento",
        "board": "Griglia",
        "keyboard": "Tastiera",
        "share": "Condividi",
        "close": "Chiudi",
        "helpTitle": "Come si gioca",
        "helpLead": "Indovina la parola in 6 tentativi. Ogni tentativo deve essere una parola inglese valida di 5 lettere. Il colore delle caselle mostra quanto sei vicino.",
        "helpGreen": "W è nella parola e al posto giusto.",
        "helpYellow": "I è nella parola, ma in un altro posto.",
        "helpGray": "G non è nella parola.",
        "helpNote": "Ogni giorno a mezzanotte UTC arriva un nuovo puzzle. L'allenamento usa un'altra parola e non cambia la serie giornaliera. La risposta è una parola inglese di cinque lettere.",
        "statsTitle": "Statistiche",
        "dist": "Distribuzione dei tentativi",
        "settingsTitle": "Impostazioni",
        "hard": "Modalità difficile",
        "hardNote": "Gli indizi già trovati vanno riusati nei tentativi successivi. Si può cambiare solo prima del primo tentativo.",
        "contrast": "Alto contrasto",
        "contrastNote": "Usa arancione e blu al posto di verde e giallo.",
        "theme": "Tema",
        "system": "Sistema",
        "dark": "Scuro",
        "light": "Chiaro",
        "aboutTitle": "Wordle su 2048 Hub",
        "about": "Indovina una parola inglese di cinque lettere in sei tentativi. Ogni giorno c'è un nuovo puzzle, e l'allenamento permette di giocare un'altra parola senza cambiare la serie giornaliera. È un gioco indipendente su 2048 Hub e non è affiliato a The New York Times.",
        "faq": "FAQ",
        "q1": "Come si gioca a Wordle?",
        "a1": "Indovina una parola inglese di cinque lettere in sei tentativi. Verde: posto giusto. Giallo: la lettera è nella parola ma in un altro posto. Grigio: la lettera non c'è.",
        "q2": "Cos'è la modalità difficile?",
        "a2": "In modalità difficile bisogna riusare tutti gli indizi già trovati. Le lettere verdi restano al loro posto e quelle gialle devono ricomparire.",
        "q3": "È il Wordle ufficiale?",
        "a3": "No. È un puzzle quotidiano indipendente su 2048 Hub e non è affiliato a The New York Times.",
        "home": "Home",
        "homeLink": "← Home · 2048 Hub",
        "card": "Puzzle quotidiano di cinque lettere",
        "i18n": {
            "daily": "Giornaliero",
            "practice": "Allenamento",
            "hard": "Difficile",
            "dailyMeta": "Giornaliero #{n}",
            "practiceMeta": "Allenamento",
            "correct": "posto giusto",
            "present": "nella parola, posto sbagliato",
            "absent": "non nella parola",
            "empty": "Vuoto",
            "enter": "Invio",
            "backspace": "Cancella",
            "nextPuzzle": "Prossimo puzzle giornaliero tra {time}",
            "wins": ["Genio", "Magnifico", "Notevole", "Splendido", "Bene", "Per un pelo"],
            "solved": "Risolto",
            "wordWas": "La parola era {word}",
            "newPractice": "Nuovo allenamento",
            "played": "Partite",
            "winPct": "% vittorie",
            "streak": "Serie",
            "maxStreak": "Serie migliore",
            "copied": "Risultato copiato",
            "copyFailed": "Copia non riuscita.",
            "notEnough": "Lettere insufficienti",
            "notInList": "Non è nell'elenco",
            "greenLock": "La lettera {n} deve essere {letter}",
            "needOne": "Il tentativo deve contenere {letter}",
            "needMany": "Il tentativo deve contenere {n} {letter}",
        },
    },
    "pt": {
        "title": "Wordle | 2048 Hub",
        "desc": "Jogue o puzzle diário de palavras em inglês com cinco letras. Seis tentativas, dicas de cor, modo difícil, estatísticas e treino.",
        "schema": "Puzzle diário de palavras em inglês com cinco letras, seis tentativas, dicas de cor, modo difícil e estatísticas. Grátis no 2048 Hub.",
        "help": "Como jogar",
        "stats": "Estatísticas",
        "settings": "Configurações",
        "mode": "Modo de jogo",
        "daily": "Diário",
        "practice": "Treino",
        "board": "Tabuleiro",
        "keyboard": "Teclado",
        "share": "Compartilhar",
        "close": "Fechar",
        "helpTitle": "Como jogar",
        "helpLead": "Descubra a palavra em 6 tentativas. Cada tentativa deve ser uma palavra inglesa válida de 5 letras. A cor das casas mostra o quanto você chegou perto.",
        "helpGreen": "W está na palavra e no lugar certo.",
        "helpYellow": "I está na palavra, mas em outro lugar.",
        "helpGray": "G não está na palavra.",
        "helpNote": "Um puzzle novo chega todo dia à meia-noite UTC. O treino usa outra palavra e não muda sua sequência diária. A resposta é uma palavra inglesa de cinco letras.",
        "statsTitle": "Estatísticas",
        "dist": "Distribuição de tentativas",
        "settingsTitle": "Configurações",
        "hard": "Modo difícil",
        "hardNote": "As dicas já reveladas precisam ser usadas nas próximas tentativas. Só pode ser alterado antes da primeira tentativa.",
        "contrast": "Alto contraste",
        "contrastNote": "Use laranja e azul no lugar de verde e amarelo.",
        "theme": "Tema",
        "system": "Sistema",
        "dark": "Escuro",
        "light": "Claro",
        "aboutTitle": "Wordle no 2048 Hub",
        "about": "Descubra uma palavra inglesa de cinco letras em seis tentativas. Há um puzzle novo todo dia, e o treino permite jogar outra palavra sem mudar a sequência diária. É um jogo independente no 2048 Hub e não tem vínculo com o The New York Times.",
        "faq": "FAQ",
        "q1": "Como jogar Wordle?",
        "a1": "Descubra uma palavra inglesa de cinco letras em seis tentativas. Verde: lugar certo. Amarelo: a letra está na palavra, mas em outro lugar. Cinza: a letra não está na palavra.",
        "q2": "O que é o modo difícil?",
        "a2": "No modo difícil, todas as dicas já reveladas precisam ser usadas. Letras verdes ficam no lugar e letras amarelas precisam aparecer de novo.",
        "q3": "Este é o Wordle oficial?",
        "a3": "Não. É um puzzle diário independente no 2048 Hub e não tem vínculo com o The New York Times.",
        "home": "Início",
        "homeLink": "← Início · 2048 Hub",
        "card": "Puzzle diário de cinco letras",
        "i18n": {
            "daily": "Diário",
            "practice": "Treino",
            "hard": "Difícil",
            "dailyMeta": "Diário #{n}",
            "practiceMeta": "Treino",
            "correct": "lugar certo",
            "present": "na palavra, lugar errado",
            "absent": "não está na palavra",
            "empty": "Vazio",
            "enter": "Enviar",
            "backspace": "Apagar",
            "nextPuzzle": "Próximo puzzle diário em {time}",
            "wins": ["Gênio", "Magnífico", "Impressionante", "Esplêndido", "Bom", "Ufa"],
            "solved": "Resolvido",
            "wordWas": "A palavra era {word}",
            "newPractice": "Novo treino",
            "played": "Jogos",
            "winPct": "% vitórias",
            "streak": "Sequência",
            "maxStreak": "Melhor sequência",
            "copied": "Resultado copiado",
            "copyFailed": "Não foi possível copiar.",
            "notEnough": "Faltam letras",
            "notInList": "Não está na lista",
            "greenLock": "A letra {n} deve ser {letter}",
            "needOne": "A tentativa deve conter {letter}",
            "needMany": "A tentativa deve conter {n} {letter}",
        },
    },
    "de": {
        "title": "Wordle | 2048 Hub",
        "desc": "Spiele das tägliche Rätsel mit englischen Fünf-Buchstaben-Wörtern. Sechs Versuche, Farbhinweise, schwerer Modus, Statistik und Übung.",
        "schema": "Tägliches Rätsel mit englischen Fünf-Buchstaben-Wörtern, sechs Versuchen, Farbhinweisen, schwerem Modus und Statistik. Kostenlos auf 2048 Hub.",
        "help": "Spielanleitung",
        "stats": "Statistik",
        "settings": "Einstellungen",
        "mode": "Spielmodus",
        "daily": "Täglich",
        "practice": "Übung",
        "board": "Spielfeld",
        "keyboard": "Tastatur",
        "share": "Teilen",
        "close": "Schließen",
        "helpTitle": "Spielanleitung",
        "helpLead": "Errate das Wort in 6 Versuchen. Jeder Versuch muss ein gültiges englisches Wort mit 5 Buchstaben sein. Die Farbe der Felder zeigt, wie nah du bist.",
        "helpGreen": "W ist im Wort und an der richtigen Stelle.",
        "helpYellow": "I ist im Wort, aber an einer anderen Stelle.",
        "helpGray": "G ist nicht im Wort.",
        "helpNote": "Jeden Tag um Mitternacht UTC kommt ein neues Rätsel. Die Übung nutzt ein anderes Wort und ändert die tägliche Serie nicht. Die Lösung ist ein englisches Wort mit fünf Buchstaben.",
        "statsTitle": "Statistik",
        "dist": "Verteilung der Versuche",
        "settingsTitle": "Einstellungen",
        "hard": "Schwerer Modus",
        "hardNote": "Bereits gefundene Hinweise müssen in späteren Versuchen verwendet werden. Der Modus lässt sich nur vor dem ersten Versuch ändern.",
        "contrast": "Hoher Kontrast",
        "contrastNote": "Orange und Blau statt Grün und Gelb verwenden.",
        "theme": "Design",
        "system": "System",
        "dark": "Dunkel",
        "light": "Hell",
        "aboutTitle": "Wordle auf 2048 Hub",
        "about": "Errate ein englisches Wort mit fünf Buchstaben in sechs Versuchen. Jeden Tag gibt es ein neues Rätsel, und im Übungsmodus kannst du ein anderes Wort spielen, ohne die tägliche Serie zu ändern. Das ist ein unabhängiges Spiel auf 2048 Hub und steht in keiner Verbindung zu The New York Times.",
        "faq": "FAQ",
        "q1": "Wie spielt man Wordle?",
        "a1": "Errate ein englisches Wort mit fünf Buchstaben in sechs Versuchen. Grün heißt richtige Stelle, Gelb heißt der Buchstabe ist im Wort, aber woanders, Grau heißt der Buchstabe kommt nicht vor.",
        "q2": "Was ist der schwere Modus?",
        "a2": "Im schweren Modus müssen alle bisherigen Hinweise weiterverwendet werden. Grüne Buchstaben bleiben an ihrer Stelle, gelbe müssen wieder vorkommen.",
        "q3": "Ist das das offizielle Wordle?",
        "a3": "Nein. Das ist ein unabhängiges tägliches Worträtsel auf 2048 Hub und steht in keiner Verbindung zu The New York Times.",
        "home": "Start",
        "homeLink": "← Start · 2048 Hub",
        "card": "Tägliches Fünf-Buchstaben-Rätsel",
        "i18n": {
            "daily": "Täglich",
            "practice": "Übung",
            "hard": "Schwer",
            "dailyMeta": "Täglich #{n}",
            "practiceMeta": "Übung",
            "correct": "richtig",
            "present": "im Wort, falsche Stelle",
            "absent": "nicht im Wort",
            "empty": "Leer",
            "enter": "OK",
            "backspace": "Löschen",
            "nextPuzzle": "Nächstes tägliches Rätsel in {time}",
            "wins": ["Genie", "Großartig", "Stark", "Klasse", "Gut", "Knapp"],
            "solved": "Gelöst",
            "wordWas": "Das Wort war {word}",
            "newPractice": "Neue Übung",
            "played": "Spiele",
            "winPct": "Sieg %",
            "streak": "Serie",
            "maxStreak": "Beste Serie",
            "copied": "Ergebnis kopiert",
            "copyFailed": "Kopieren fehlgeschlagen.",
            "notEnough": "Nicht genug Buchstaben",
            "notInList": "Nicht in der Wortliste",
            "greenLock": "Buchstabe {n} muss {letter} sein",
            "needOne": "Der Versuch muss {letter} enthalten",
            "needMany": "Der Versuch muss {n} {letter} enthalten",
        },
    },
    "tr": {
        "title": "Wordle | 2048 Hub",
        "desc": "Tarayıcıda günlük beş harfli İngilizce kelime bulmacası. Altı deneme, renk ipuçları, zor mod, istatistik ve alıştırma.",
        "schema": "Günlük beş harfli İngilizce kelime bulmacası. Altı deneme, renk ipuçları, zor mod ve istatistik. 2048 Hub'da ücretsiz.",
        "help": "Nasıl oynanır",
        "stats": "İstatistik",
        "settings": "Ayarlar",
        "mode": "Oyun modu",
        "daily": "Günlük",
        "practice": "Alıştırma",
        "board": "Tahmin tablosu",
        "keyboard": "Klavye",
        "share": "Paylaş",
        "close": "Kapat",
        "helpTitle": "Nasıl oynanır",
        "helpLead": "Kelimeyi 6 denemede bulun. Her deneme geçerli bir 5 harfli İngilizce kelime olmalı. Kutuların rengi ne kadar yaklaştığınızı gösterir.",
        "helpGreen": "W kelimede ve doğru yerde.",
        "helpYellow": "I kelimede ama başka bir yerde.",
        "helpGray": "G kelimede yok.",
        "helpNote": "Her gün UTC gece yarısında yeni bir bulmaca gelir. Alıştırma ayrı bir kelime kullanır ve günlük seriyi değiştirmez. Cevap beş harfli bir İngilizce kelimedir.",
        "statsTitle": "İstatistik",
        "dist": "Deneme dağılımı",
        "settingsTitle": "Ayarlar",
        "hard": "Zor mod",
        "hardNote": "Açılan ipuçları sonraki denemelerde kullanılmalıdır. Yalnızca ilk denemeden önce değiştirilebilir.",
        "contrast": "Yüksek kontrast",
        "contrastNote": "Yeşil ve sarı yerine turuncu ve mavi kullan.",
        "theme": "Tema",
        "system": "Sistem",
        "dark": "Koyu",
        "light": "Açık",
        "aboutTitle": "2048 Hub'da Wordle",
        "about": "Beş harfli bir İngilizce kelimeyi altı denemede bulun. Her gün yeni bir bulmaca gelir. Alıştırma modu günlük seriyi değiştirmeden başka bir kelime oynatır. Bu, 2048 Hub üzerindeki bağımsız bir oyundur ve The New York Times ile bağlantılı değildir.",
        "faq": "SSS",
        "q1": "Wordle nasıl oynanır?",
        "a1": "Beş harfli bir İngilizce kelimeyi altı denemede bulun. Yeşil doğru yer, sarı harf kelimede ama başka yerde, gri harf kelimede yok demektir.",
        "q2": "Zor mod nedir?",
        "a2": "Zor modda önceki ipuçlarının hepsi sonraki denemelerde kullanılmalıdır. Yeşil harfler yerinde kalır, sarı harfler yeniden kullanılmalıdır.",
        "q3": "Bu resmi Wordle mı?",
        "a3": "Hayır. Bu, 2048 Hub üzerindeki bağımsız bir günlük kelime bulmacasıdır ve The New York Times ile bağlantılı değildir.",
        "home": "Ana sayfa",
        "homeLink": "← Ana sayfa · 2048 Hub",
        "card": "Günlük beş harfli kelime bulmacası",
        "i18n": {
            "daily": "Günlük",
            "practice": "Alıştırma",
            "hard": "Zor",
            "dailyMeta": "Günlük #{n}",
            "practiceMeta": "Alıştırma",
            "correct": "doğru yer",
            "present": "kelimede, yanlış yer",
            "absent": "kelimede yok",
            "empty": "Boş",
            "enter": "Gir",
            "backspace": "Sil",
            "nextPuzzle": "Sonraki günlük bulmaca {time}",
            "wins": ["Dahi", "Muhteşem", "Etkileyici", "Harika", "İyi", "Ucuz atlattın"],
            "solved": "Çözüldü",
            "wordWas": "Kelime {word} idi",
            "newPractice": "Yeni alıştırma",
            "played": "Oyun",
            "winPct": "Kazanma %",
            "streak": "Seri",
            "maxStreak": "En iyi seri",
            "copied": "Sonuç kopyalandı",
            "copyFailed": "Kopyalanamadı.",
            "notEnough": "Harf eksik",
            "notInList": "Kelime listesinde yok",
            "greenLock": "{n}. harf {letter} olmalı",
            "needOne": "Tahmin {letter} içermeli",
            "needMany": "Tahmin {n} tane {letter} içermeli",
        },
    },
    "ko": {
        "title": "Wordle | 2048 Hub",
        "desc": "브라우저에서 매일 영어 다섯 글자 단어 퍼즐을 플레이하세요. 여섯 번의 기회, 색 힌트, 하드 모드, 통계, 연습 모드.",
        "schema": "매일 영어 다섯 글자 단어 퍼즐. 여섯 번의 추측, 색 힌트, 하드 모드, 통계. 2048 Hub에서 무료.",
        "help": "플레이 방법",
        "stats": "통계",
        "settings": "설정",
        "mode": "게임 모드",
        "daily": "데일리",
        "practice": "연습",
        "board": "추측 보드",
        "keyboard": "키보드",
        "share": "공유",
        "close": "닫기",
        "helpTitle": "플레이 방법",
        "helpLead": "6번 안에 단어를 맞히세요. 각 추측은 실제 영어 5글자 단어여야 합니다. 타일 색이 얼마나 가까운지 알려 줍니다.",
        "helpGreen": "W는 단어에 있고 위치도 맞습니다.",
        "helpYellow": "I는 단어에 있지만 위치가 다릅니다.",
        "helpGray": "G는 단어에 없습니다.",
        "helpNote": "매일 UTC 자정에 새 퍼즐이 나옵니다. 연습 모드는 다른 단어를 쓰며 데일리 연속 기록에 영향을 주지 않습니다. 정답은 영어 다섯 글자입니다.",
        "statsTitle": "통계",
        "dist": "추측 횟수 분포",
        "settingsTitle": "설정",
        "hard": "하드 모드",
        "hardNote": "이미 나온 힌트는 다음 추측에서도 써야 합니다. 첫 추측 전에만 바꿀 수 있습니다.",
        "contrast": "고대비",
        "contrastNote": "초록과 노랑 대신 주황과 파랑을 사용합니다.",
        "theme": "테마",
        "system": "시스템",
        "dark": "어둡게",
        "light": "밝게",
        "aboutTitle": "2048 Hub의 Wordle",
        "about": "여섯 번 안에 영어 다섯 글자 단어를 맞히세요. 매일 새 퍼즐이 나오고, 연습 모드는 데일리 연속 기록을 바꾸지 않은 채 다른 단어를 플레이합니다. 2048 Hub의 독립 게임이며 The New York Times와 관련이 없습니다.",
        "faq": "FAQ",
        "q1": "Wordle은 어떻게 플레이하나요?",
        "a1": "여섯 번 안에 영어 다섯 글자 단어를 맞히세요. 초록은 위치가 맞음, 노랑은 단어에 있지만 위치가 다름, 회색은 단어에 없음입니다.",
        "q2": "하드 모드란?",
        "a2": "하드 모드에서는 이전 힌트를 다음 추측에서도 써야 합니다. 초록 글자는 같은 자리에 두고, 노랑 글자는 다시 사용해야 합니다.",
        "q3": "공식 Wordle인가요?",
        "a3": "아니요. 2048 Hub의 독립적인 매일 단어 퍼즐이며 The New York Times와 관련이 없습니다.",
        "home": "홈",
        "homeLink": "← 홈 · 2048 Hub",
        "card": "매일 다섯 글자 단어 퍼즐",
        "i18n": {
            "daily": "데일리",
            "practice": "연습",
            "hard": "하드",
            "dailyMeta": "데일리 #{n}",
            "practiceMeta": "연습",
            "correct": "위치 맞음",
            "present": "단어에 있지만 위치 다름",
            "absent": "단어에 없음",
            "empty": "빈칸",
            "enter": "입력",
            "backspace": "지우기",
            "nextPuzzle": "다음 데일리까지 {time}",
            "wins": ["천재", "대단해요", "멋져요", "훌륭해요", "좋아요", "아슬아슬"],
            "solved": "해결",
            "wordWas": "정답은 {word}",
            "newPractice": "새 연습",
            "played": "플레이",
            "winPct": "승률",
            "streak": "연속",
            "maxStreak": "최장 연속",
            "copied": "결과를 복사했습니다",
            "copyFailed": "복사하지 못했습니다.",
            "notEnough": "글자가 부족합니다",
            "notInList": "단어 목록에 없습니다",
            "greenLock": "{n}번째 글자는 {letter}여야 합니다",
            "needOne": "추측에 {letter}가 있어야 합니다",
            "needMany": "추측에 {letter}가 {n}개 있어야 합니다",
        },
    },
}

OG_IMAGE = "https://2048hub.com/og/games/wordle.png"
OG_LOCALES = {
    "en": "en_US",
    "ja": "ja_JP",
    "es": "es_ES",
    "fr": "fr_FR",
    "it": "it_IT",
    "pt": "pt_BR",
    "de": "de_DE",
    "tr": "tr_TR",
    "ko": "ko_KR",
}
LANG_LABELS = (
    ("en", "English"),
    ("ja", "日本語"),
    ("es", "Español"),
    ("fr", "Français"),
    ("it", "Italiano"),
    ("pt", "Português"),
    ("de", "Deutsch"),
    ("tr", "Türkçe"),
    ("ko", "한국어"),
)

# Search and citation copy. Titles stay specific; descriptions stay under 170 characters.
SEO = {
    "en": {
        "help": "How to play",
        "stats": "Statistics",
        "settings": "Settings",
        "mode": "Game mode",
        "daily": "Daily",
        "practice": "Practice",
        "board": "Guess board",
        "keyboard": "Keyboard",
        "share": "Share",
        "close": "Close",
        "helpTitle": "How to play",
        "helpLead": "Guess the word in 6 tries. Each guess must be a valid 5-letter English word. The color of the tiles shows how close your guess was.",
        "helpGreen": "W is in the word and in the correct spot.",
        "helpYellow": "I is in the word but in the wrong spot.",
        "helpGray": "G is not in the word in any spot.",
        "helpNote": "A new puzzle arrives each day at midnight UTC. Practice mode starts a separate word and does not change your daily streak. The answer is a five-letter English word.",
        "statsTitle": "Statistics",
        "dist": "Guess distribution",
        "settingsTitle": "Settings",
        "hard": "Hard mode",
        "hardNote": "Any revealed hints must be used in later guesses. Can only be changed before the first guess.",
        "contrast": "High contrast",
        "contrastNote": "Use orange and blue instead of green and yellow.",
        "theme": "Theme",
        "system": "System",
        "dark": "Dark",
        "light": "Light",
        "aboutTitle": "Wordle on 2048 Hub",
        "about": "Guess a five-letter English word in six tries. A new puzzle arrives each day at midnight UTC, and practice mode lets you play another word without changing your daily streak. This is an independent game on 2048 Hub and is not affiliated with The New York Times.",
        "faq": "FAQ",
        "q1": "How do you play Wordle?",
        "a1": "Guess a five-letter English word in six tries. Green means the letter is in the right place, yellow means it is in the word but in another place, and gray means it is not in the word.",
        "q2": "What is hard mode?",
        "a2": "In hard mode, every clue from earlier guesses must be used. Green letters stay in place, and yellow letters must appear again.",
        "q3": "Is this the official Wordle?",
        "a3": "No. This is an independent daily word puzzle on 2048 Hub. It is not affiliated with The New York Times.",
        "home": "Home",
        "homeLink": "← Home · 2048 Hub",
        "title": "Wordle: Daily Five-Letter Word Puzzle | 2048 Hub",
        "desc": "Play a free daily word puzzle. Guess a five-letter English word in six tries, with color clues, hard mode, stats, and practice.",
        "schema": "Free daily five-letter English word puzzle. Six guesses, color clues, hard mode, stats, and a practice round. A new puzzle starts at midnight UTC.",
        "imageAlt": "Wordle tiles spelling WORDS on 2048 Hub",
        "rulesTitle": "Rules",
        "rule1": "Guess a real five-letter English word. You have six tries.",
        "rule2": "Green means the letter is in the right place. Yellow means it is in the word but in another place. Gray means it is not in the word, or that extra copies are not needed.",
        "rule3": "A new daily puzzle starts at midnight UTC. Practice uses a separate word and does not change the daily streak.",
        "rule4": "Hard mode must be turned on before the first guess. Later guesses must reuse the clues already revealed.",
        "q4": "When does the daily puzzle change?",
        "a4": "The daily puzzle changes at midnight UTC. Every language page uses the same English answer for that date.",
        "q5": "How are repeated letters scored?",
        "a5": "A letter is marked only as many times as it appears in the answer. Extra copies stay gray unless the answer contains that letter again.",
        "q6": "Does practice mode affect the daily streak?",
        "a6": "No. Practice starts a separate word. It does not change the daily streak or the daily statistics.",
        "q7": "Are the answers English on every language page?",
        "a7": "Yes. The page language changes the interface, help, and FAQ. Each answer and each valid guess is still a five-letter English word.",
        "q8": "Is Wordle free to play here?",
        "a8": "Yes. Wordle on 2048 Hub is free in the browser. No account or download is required. Progress stays in this browser.",
        "related": "Related puzzle:",
        "nerdle": "Nerdle, the daily equation puzzle",
        "langsTitle": "Languages",
        "backAria": "Back to 2048 Hub",
        "features": [
            "Daily five-letter English word",
            "Six guesses with green, yellow, and gray clues",
            "Hard mode, statistics, and a practice round",
        ],
    },
    "ja": {
        "title": "Wordle：毎日の5文字英単語パズル | 2048 Hub",
        "desc": "無料の毎日単語パズル。5文字の英単語を6回以内に当てます。色のヒント、ハードモード、成績、練習モード付き。",
        "schema": "無料の毎日5文字英単語パズル。6回の推測、色のヒント、ハードモード、成績、練習モード。問題はUTC 0時に切り替わります。",
        "imageAlt": "2048 HubのWordle。WORDSと並んだ色付きタイル",
        "rulesTitle": "ルール",
        "rule1": "実在する5文字の英単語を推測します。チャンスは6回です。",
        "rule2": "緑は位置が正しい、黄は単語にあるが位置が違う、灰は単語にない、またはその文字の余りです。",
        "rule3": "デイリー問題は UTC 0時に切り替わります。練習は別の単語で、デイリーの連続記録は変わりません。",
        "rule4": "ハードモードは最初の推測より前だけ切り替えできます。以降の推測では出たヒントを使います。",
        "q4": "デイリー問題はいつ変わりますか？",
        "a4": "毎日 UTC 0時に新しい問題になります。その日の答えは、どの言語ページでも同じ英単語です。",
        "q5": "同じ文字が複数あるときは？",
        "a5": "文字は答えにある回数だけ色が付きます。答えにそれ以上なければ、余った同じ文字は灰色になります。",
        "q6": "練習モードは連続記録に影響しますか？",
        "a6": "いいえ。練習は別の単語です。デイリーの連続記録も成績も変わりません。",
        "q7": "どの言語ページでも答えは英語ですか？",
        "a7": "はい。画面、遊び方、FAQは各言語です。答えと有効な推測は、どのページでも5文字の英単語です。",
        "q8": "ここでWordleは無料ですか？",
        "a8": "はい。2048 HubのWordleはブラウザで無料です。登録もダウンロードも不要です。記録はこのブラウザに残ります。",
        "related": "関連パズル：",
        "nerdle": "Nerdle（毎日の数式パズル）",
        "langsTitle": "言語",
        "backAria": "2048 Hubに戻る",
        "features": ["毎日の5文字英単語", "6回の推測と緑・黄・灰のヒント", "ハードモード、成績、練習モード"],
    },
    "es": {
        "title": "Wordle: puzzle diario de cinco letras | 2048 Hub",
        "desc": "Puzzle diario gratis. Adivina una palabra inglesa de cinco letras en seis intentos, con pistas de color, modo difícil, estadísticas y práctica.",
        "schema": "Puzzle diario y gratuito de palabras inglesas de cinco letras. Seis intentos, pistas de color, modo difícil, estadísticas y práctica. Cambia a medianoche UTC.",
        "imageAlt": "Fichas de Wordle que forman WORDS en 2048 Hub",
        "rulesTitle": "Reglas",
        "rule1": "Adivina una palabra inglesa real de cinco letras. Tienes seis intentos.",
        "rule2": "Verde: lugar correcto. Amarillo: la letra está en la palabra, pero en otro lugar. Gris: no está, o sobra porque el resto ya está marcado.",
        "rule3": "El puzzle diario cambia a medianoche UTC. La práctica usa otra palabra y no cambia la racha diaria.",
        "rule4": "El modo difícil solo se activa antes del primer intento. Los intentos siguientes deben usar las pistas ya reveladas.",
        "q4": "¿Cuándo cambia el puzzle diario?",
        "a4": "Cambia a medianoche UTC. Todas las páginas de idioma usan la misma respuesta en inglés para esa fecha.",
        "q5": "¿Cómo se marcan las letras repetidas?",
        "a5": "Una letra se marca solo tantas veces como aparece en la respuesta. Las copias de más quedan grises si la respuesta no tiene esa letra otra vez.",
        "q6": "¿La práctica afecta la racha diaria?",
        "a6": "No. La práctica usa otra palabra. No cambia la racha diaria ni las estadísticas diarias.",
        "q7": "¿Las respuestas son en inglés en todas las páginas?",
        "a7": "Sí. El idioma de la página cambia la interfaz, la ayuda y las preguntas. La respuesta y cada intento válido siguen siendo una palabra inglesa de cinco letras.",
        "q8": "¿Se puede jugar gratis aquí?",
        "a8": "Sí. Wordle en 2048 Hub es gratis en el navegador. No hace falta cuenta ni descarga. El progreso se guarda en este navegador.",
        "related": "Puzzle relacionado:",
        "nerdle": "Nerdle, el puzzle diario de ecuaciones",
        "langsTitle": "Idiomas",
        "backAria": "Volver a 2048 Hub",
        "features": ["Palabra inglesa diaria de cinco letras", "Seis intentos con pistas verde, amarilla y gris", "Modo difícil, estadísticas y práctica"],
    },
    "fr": {
        "title": "Wordle : puzzle quotidien de cinq lettres | 2048 Hub",
        "desc": "Puzzle quotidien gratuit. Trouvez un mot anglais de cinq lettres en six essais, avec indices de couleur, mode difficile, statistiques et entraînement.",
        "schema": "Puzzle quotidien gratuit de mots anglais de cinq lettres. Six essais, indices de couleur, mode difficile, statistiques et entraînement. Nouveau puzzle à minuit UTC.",
        "imageAlt": "Tuiles Wordle formant WORDS sur 2048 Hub",
        "rulesTitle": "Règles",
        "rule1": "Trouvez un vrai mot anglais de cinq lettres. Vous avez six essais.",
        "rule2": "Vert : bonne place. Jaune : la lettre est dans le mot, mais ailleurs. Gris : absente, ou en trop si les autres copies sont déjà marquées.",
        "rule3": "Le puzzle quotidien change à minuit UTC. L'entraînement utilise un autre mot et ne change pas la série quotidienne.",
        "rule4": "Le mode difficile se choisit avant le premier essai. Les essais suivants doivent réutiliser les indices déjà trouvés.",
        "q4": "Quand le puzzle quotidien change-t-il ?",
        "a4": "Il change à minuit UTC. Toutes les pages de langue utilisent la même réponse anglaise pour cette date.",
        "q5": "Comment sont notées les lettres répétées ?",
        "a5": "Une lettre n'est marquée qu'autant de fois qu'elle apparaît dans la réponse. Les copies en trop restent grises si la réponse n'a pas cette lettre une fois de plus.",
        "q6": "L'entraînement change-t-il la série quotidienne ?",
        "a6": "Non. L'entraînement utilise un autre mot. Il ne change ni la série quotidienne ni les statistiques du jour.",
        "q7": "Les réponses sont-elles en anglais sur chaque page ?",
        "a7": "Oui. La langue de la page traduit l'interface, l'aide et la FAQ. La réponse et chaque essai valide restent un mot anglais de cinq lettres.",
        "q8": "Peut-on jouer gratuitement ici ?",
        "a8": "Oui. Wordle sur 2048 Hub est gratuit dans le navigateur. Aucun compte ni téléchargement n'est requis. La progression reste dans ce navigateur.",
        "related": "Puzzle voisin :",
        "nerdle": "Nerdle, le puzzle quotidien d'équations",
        "langsTitle": "Langues",
        "backAria": "Retour à 2048 Hub",
        "features": ["Mot anglais quotidien de cinq lettres", "Six essais avec indices verts, jaunes et gris", "Mode difficile, statistiques et entraînement"],
    },
    "it": {
        "title": "Wordle: puzzle quotidiano di cinque lettere | 2048 Hub",
        "desc": "Puzzle quotidiano gratis. Indovina una parola inglese di cinque lettere in sei tentativi, con indizi di colore, modalità difficile, statistiche e allenamento.",
        "schema": "Puzzle quotidiano gratuito di parole inglesi di cinque lettere. Sei tentativi, indizi di colore, modalità difficile, statistiche e allenamento. Cambia a mezzanotte UTC.",
        "imageAlt": "Tessere Wordle che formano WORDS su 2048 Hub",
        "rulesTitle": "Regole",
        "rule1": "Indovina una vera parola inglese di cinque lettere. Hai sei tentativi.",
        "rule2": "Verde: posto giusto. Giallo: la lettera è nella parola ma in un altro posto. Grigio: non c'è, oppure è in più se le altre copie sono già segnate.",
        "rule3": "Il puzzle quotidiano cambia a mezzanotte UTC. L'allenamento usa un'altra parola e non cambia la serie giornaliera.",
        "rule4": "La modalità difficile si sceglie prima del primo tentativo. I tentativi successivi devono riusare gli indizi già trovati.",
        "q4": "Quando cambia il puzzle quotidiano?",
        "a4": "Cambia a mezzanotte UTC. Tutte le pagine nelle varie lingue usano la stessa risposta inglese per quella data.",
        "q5": "Come vengono segnate le lettere ripetute?",
        "a5": "Una lettera viene segnata solo tante volte quante appare nella risposta. Le copie in più restano grigie se la risposta non contiene di nuovo quella lettera.",
        "q6": "L'allenamento cambia la serie giornaliera?",
        "a6": "No. L'allenamento usa un'altra parola. Non cambia la serie giornaliera né le statistiche del giorno.",
        "q7": "Le risposte sono in inglese su ogni pagina?",
        "a7": "Sì. La lingua della pagina traduce interfaccia, guida e FAQ. La risposta e ogni tentativo valido restano una parola inglese di cinque lettere.",
        "q8": "Si può giocare gratis qui?",
        "a8": "Sì. Wordle su 2048 Hub è gratis nel browser. Non servono account né download. I progressi restano in questo browser.",
        "related": "Puzzle collegato:",
        "nerdle": "Nerdle, il puzzle quotidiano di equazioni",
        "langsTitle": "Lingue",
        "backAria": "Torna a 2048 Hub",
        "features": ["Parola inglese quotidiana di cinque lettere", "Sei tentativi con indizi verdi, gialli e grigi", "Modalità difficile, statistiche e allenamento"],
    },
    "pt": {
        "title": "Wordle: puzzle diário de cinco letras | 2048 Hub",
        "desc": "Puzzle diário grátis. Descubra uma palavra inglesa de cinco letras em seis tentativas, com dicas de cor, modo difícil, estatísticas e treino.",
        "schema": "Puzzle diário e gratuito de palavras em inglês com cinco letras. Seis tentativas, dicas de cor, modo difícil, estatísticas e treino. Muda à meia-noite UTC.",
        "imageAlt": "Peças do Wordle formando WORDS no 2048 Hub",
        "rulesTitle": "Regras",
        "rule1": "Descubra uma palavra inglesa real de cinco letras. Você tem seis tentativas.",
        "rule2": "Verde: lugar certo. Amarelo: a letra está na palavra, mas em outro lugar. Cinza: não está, ou sobra porque as outras cópias já foram marcadas.",
        "rule3": "O puzzle diário muda à meia-noite UTC. O treino usa outra palavra e não muda a sequência diária.",
        "rule4": "O modo difícil só pode ser ligado antes da primeira tentativa. As tentativas seguintes precisam usar as dicas já reveladas.",
        "q4": "Quando o puzzle diário muda?",
        "a4": "Muda à meia-noite UTC. Todas as páginas de idioma usam a mesma resposta em inglês naquela data.",
        "q5": "Como as letras repetidas são marcadas?",
        "a5": "Uma letra é marcada só tantas vezes quantas aparece na resposta. Cópias extras ficam cinza se a resposta não tiver essa letra de novo.",
        "q6": "O treino afeta a sequência diária?",
        "a6": "Não. O treino usa outra palavra. Não muda a sequência diária nem as estatísticas do dia.",
        "q7": "As respostas são em inglês em todas as páginas?",
        "a7": "Sim. O idioma da página traduz a interface, a ajuda e o FAQ. A resposta e cada tentativa válida continuam sendo uma palavra inglesa de cinco letras.",
        "q8": "Dá para jogar de graça aqui?",
        "a8": "Sim. O Wordle no 2048 Hub é grátis no navegador. Não precisa de conta nem de download. O progresso fica neste navegador.",
        "related": "Puzzle relacionado:",
        "nerdle": "Nerdle, o puzzle diário de equações",
        "langsTitle": "Idiomas",
        "backAria": "Voltar ao 2048 Hub",
        "features": ["Palavra inglesa diária de cinco letras", "Seis tentativas com dicas verde, amarela e cinza", "Modo difícil, estatísticas e treino"],
    },
    "de": {
        "title": "Wordle: tägliches Fünf-Buchstaben-Rätsel | 2048 Hub",
        "desc": "Kostenloses Tagesrätsel. Errate ein englisches Wort mit fünf Buchstaben in sechs Versuchen, mit Farbhinweisen, schwerem Modus, Statistik und Übung.",
        "schema": "Kostenloses tägliches Rätsel mit englischen Fünf-Buchstaben-Wörtern. Sechs Versuche, Farbhinweise, schwerer Modus, Statistik und Übung. Wechsel um Mitternacht UTC.",
        "imageAlt": "Wordle-Felder mit dem Wort WORDS auf 2048 Hub",
        "rulesTitle": "Regeln",
        "rule1": "Errate ein echtes englisches Wort mit fünf Buchstaben. Du hast sechs Versuche.",
        "rule2": "Grün: richtige Stelle. Gelb: der Buchstabe ist im Wort, aber woanders. Grau: nicht im Wort, oder überzählig, wenn die anderen Vorkommen schon markiert sind.",
        "rule3": "Das Tagesrätsel wechselt um Mitternacht UTC. Die Übung nutzt ein anderes Wort und ändert die tägliche Serie nicht.",
        "rule4": "Der schwere Modus lässt sich nur vor dem ersten Versuch einschalten. Spätere Versuche müssen die schon gefundenen Hinweise verwenden.",
        "q4": "Wann wechselt das Tagesrätsel?",
        "a4": "Es wechselt um Mitternacht UTC. Alle Sprachseiten verwenden an diesem Datum dieselbe englische Lösung.",
        "q5": "Wie werden doppelte Buchstaben gewertet?",
        "a5": "Ein Buchstabe wird nur so oft markiert, wie er in der Lösung vorkommt. Überzählige Kopien bleiben grau, wenn die Lösung diesen Buchstaben nicht noch einmal hat.",
        "q6": "Ändert der Übungsmodus die tägliche Serie?",
        "a6": "Nein. Die Übung nutzt ein anderes Wort. Sie ändert weder die tägliche Serie noch die Tagesstatistik.",
        "q7": "Sind die Lösungen auf jeder Sprachseite Englisch?",
        "a7": "Ja. Die Seitensprache übersetzt Oberfläche, Hilfe und FAQ. Lösung und jeder gültige Versuch bleiben ein englisches Wort mit fünf Buchstaben.",
        "q8": "Kann man hier kostenlos spielen?",
        "a8": "Ja. Wordle auf 2048 Hub ist im Browser kostenlos. Konto und Download sind nicht nötig. Der Fortschritt bleibt in diesem Browser.",
        "related": "Verwandtes Rätsel:",
        "nerdle": "Nerdle, das tägliche Gleichungsrätsel",
        "langsTitle": "Sprachen",
        "backAria": "Zurück zu 2048 Hub",
        "features": ["Tägliches englisches Wort mit fünf Buchstaben", "Sechs Versuche mit grünen, gelben und grauen Hinweisen", "Schwerer Modus, Statistik und Übung"],
    },
    "tr": {
        "title": "Wordle: günlük beş harfli kelime bulmacası | 2048 Hub",
        "desc": "Ücretsiz günlük kelime bulmacası. Beş harfli İngilizce kelimeyi altı denemede bulun. Renk ipuçları, zor mod, istatistik ve alıştırma var.",
        "schema": "Ücretsiz günlük beş harfli İngilizce kelime bulmacası. Altı deneme, renk ipuçları, zor mod, istatistik ve alıştırma. Bulmaca UTC gece yarısında değişir.",
        "imageAlt": "2048 Hub Wordle kutularında WORDS yazısı",
        "rulesTitle": "Kurallar",
        "rule1": "Gerçek bir beş harfli İngilizce kelime tahmin edin. Altı denemeniz var.",
        "rule2": "Yeşil doğru yerdir. Sarı harf kelimededir ama başka yerdedir. Gri harf kelimede yoktur veya diğer kopyalar işaretlendiği için fazladır.",
        "rule3": "Günlük bulmaca UTC gece yarısında değişir. Alıştırma ayrı bir kelime kullanır ve günlük seriyi değiştirmez.",
        "rule4": "Zor mod yalnızca ilk denemeden önce açılır. Sonraki denemeler açılmış ipuçlarını kullanmalıdır.",
        "q4": "Günlük bulmaca ne zaman değişir?",
        "a4": "UTC gece yarısında değişir. O tarihte tüm dil sayfaları aynı İngilizce cevabı kullanır.",
        "q5": "Tekrarlanan harfler nasıl işaretlenir?",
        "a5": "Bir harf, cevapta kaç kez geçiyorsa o kadar işaretlenir. Cevapta bir daha yoksa fazla kopyalar gri kalır.",
        "q6": "Alıştırma günlük seriyi etkiler mi?",
        "a6": "Hayır. Alıştırma ayrı bir kelime kullanır. Günlük seriyi ve günlük istatistiği değiştirmez.",
        "q7": "Her dil sayfasında cevaplar İngilizce mi?",
        "a7": "Evet. Sayfa dili arayüzü, yardımı ve soruları çevirir. Cevap ve her geçerli tahmin yine beş harfli bir İngilizce kelimedir.",
        "q8": "Burada ücretsiz oynanır mı?",
        "a8": "Evet. 2048 Hub'daki Wordle tarayıcıda ücretsizdir. Hesap veya indirme gerekmez. İlerleme bu tarayıcıda kalır.",
        "related": "İlgili bulmaca:",
        "nerdle": "Nerdle, günlük denklem bulmacası",
        "langsTitle": "Diller",
        "backAria": "2048 Hub'a dön",
        "features": ["Günlük beş harfli İngilizce kelime", "Yeşil, sarı ve gri ipuçlarıyla altı deneme", "Zor mod, istatistik ve alıştırma"],
    },
    "ko": {
        "title": "Wordle: 매일 다섯 글자 단어 퍼즐 | 2048 Hub",
        "desc": "무료 매일 단어 퍼즐. 영어 다섯 글자 단어를 여섯 번 안에 맞히세요. 색 힌트, 하드 모드, 통계, 연습 모드가 있습니다.",
        "schema": "무료 매일 영어 다섯 글자 단어 퍼즐. 여섯 번의 추측, 색 힌트, 하드 모드, 통계, 연습. 퍼즐은 UTC 자정에 바뀝니다.",
        "imageAlt": "2048 Hub Wordle 타일에 적힌 WORDS",
        "rulesTitle": "규칙",
        "rule1": "실제 영어 다섯 글자 단어를 맞히세요. 기회는 여섯 번입니다.",
        "rule2": "초록은 위치가 맞음, 노랑은 단어에 있지만 위치가 다름, 회색은 단어에 없거나 이미 표시된 글자의 나머지입니다.",
        "rule3": "데일리 퍼즐은 UTC 자정에 바뀝니다. 연습은 다른 단어를 쓰며 데일리 연속 기록을 바꾸지 않습니다.",
        "rule4": "하드 모드는 첫 추측 전에만 켤 수 있습니다. 이후 추측은 이미 나온 힌트를 써야 합니다.",
        "q4": "데일리 퍼즐은 언제 바뀌나요?",
        "a4": "UTC 자정에 바뀝니다. 그날은 모든 언어 페이지가 같은 영어 정답을 사용합니다.",
        "q5": "같은 글자가 여러 개면 어떻게 표시되나요?",
        "a5": "글자는 정답에 나온 횟수만큼만 표시됩니다. 정답에 더 없으면 남은 같은 글자는 회색입니다.",
        "q6": "연습 모드가 데일리 연속 기록에 영향을 주나요?",
        "a6": "아니요. 연습은 다른 단어를 사용합니다. 데일리 연속 기록과 그날의 통계는 바뀌지 않습니다.",
        "q7": "모든 언어 페이지의 정답이 영어인가요?",
        "a7": "네. 페이지 언어는 화면, 도움말, FAQ를 바꿉니다. 정답과 유효한 추측은 여전히 영어 다섯 글자 단어입니다.",
        "q8": "여기서 무료로 플레이할 수 있나요?",
        "a8": "네. 2048 Hub의 Wordle은 브라우저에서 무료입니다. 계정이나 다운로드가 필요 없습니다. 기록은 이 브라우저에 남습니다.",
        "related": "관련 퍼즐:",
        "nerdle": "Nerdle, 매일 수식 퍼즐",
        "langsTitle": "언어",
        "backAria": "2048 Hub로 돌아가기",
        "features": ["매일 영어 다섯 글자 단어", "초록, 노랑, 회색 힌트와 여섯 번의 추측", "하드 모드, 통계, 연습"],
    },
}


def page_copy(locale: str) -> dict:
    merged = dict(COPY[locale]) if locale != "en" else {}
    merged.update(SEO[locale])
    return merged


def js_string(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)


def wordle_url(folder: str) -> str:
    if folder == "en":
        return f"{SITE}/wordle/"
    return f"{SITE}/{folder}/wordle/"


def locale_alternate_tags(current: str) -> str:
    lines = []
    for folder, code in OG_LOCALES.items():
        if folder == current:
            continue
        lines.append(f'  <meta property="og:locale:alternate" content="{code}">')
    return "\n".join(lines)


def faq_json(c: dict) -> str:
    entities = []
    for i in range(1, 9):
        entities.append(
            {
                "@type": "Question",
                "name": c[f"q{i}"],
                "acceptedAnswer": {"@type": "Answer", "text": c[f"a{i}"]},
            }
        )
    payload = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": entities,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def app_json(c: dict, canon: str, lang: str) -> str:
    payload = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": "Wordle",
        "description": c["schema"],
        "url": canon,
        "inLanguage": lang,
        "applicationCategory": "Game",
        "genre": "Word puzzle",
        "operatingSystem": "Web Browser",
        "browserRequirements": "Requires JavaScript",
        "isAccessibleForFree": True,
        "isFamilyFriendly": True,
        "datePublished": "2026-12-16",
        "featureList": c["features"],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "publisher": {"@type": "Organization", "name": "2048 Hub", "url": "https://2048hub.com/"},
        "isPartOf": {"@type": "WebSite", "name": "2048 Hub", "url": "https://2048hub.com/"},
        "image": OG_IMAGE,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def crumb_json(home_name: str, home_url: str, canon: str) -> str:
    payload = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": home_name, "item": home_url},
            {"@type": "ListItem", "position": 2, "name": "Wordle", "item": canon},
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def about_html(c: dict, locale: str) -> str:
    home = f"{SITE}/" if locale == "en" else f"{SITE}/{locale}/"
    nerdle = f"{SITE}/nerdle/" if locale == "en" else f"{SITE}/{locale}/nerdle/"
    faqs = "\n".join(
        f"    <h4>{c[f'q{i}']}</h4>\n    <p>{c[f'a{i}']}</p>" for i in range(1, 9)
    )
    langs = " ".join(
        f'<a href="{wordle_url(folder)}">{label}</a>' for folder, label in LANG_LABELS
    )
    return f"""  <section class="game-about">
    <h2>{c["aboutTitle"]}</h2>
    <p>{c["about"]}</p>
    <h3>{c["rulesTitle"]}</h3>
    <ul>
      <li>{c["rule1"]}</li>
      <li>{c["rule2"]}</li>
      <li>{c["rule3"]}</li>
      <li>{c["rule4"]}</li>
    </ul>
    <h3>{c["faq"]}</h3>
{faqs}
    <p>{c["related"]} <a href="{nerdle}">{c["nerdle"]}</a></p>
    <h3>{c["langsTitle"]}</h3>
    <p class="lang-links">{langs}</p>
    <p><a href="{home}">{c["homeLink"]}</a></p>
  </section>"""


def head_meta(c: dict, locale: str, canon: str, lang: str) -> str:
    return f"""  <title>{c["title"]}</title>
  <meta name="description" content="{c["desc"]}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{canon}">
  <link rel="icon" type="image/png" href="./logo.png">
  <link rel="apple-touch-icon" href="./logo.png">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canon}">
  <meta property="og:title" content="{c["title"]}">
  <meta property="og:description" content="{c["desc"]}">
  <meta property="og:site_name" content="2048 Hub">
  <meta property="og:locale" content="{OG_LOCALES[locale]}">
{locale_alternate_tags(locale)}
  <meta property="og:image" content="{OG_IMAGE}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{c["imageAlt"]}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{OG_IMAGE}">
  <meta name="twitter:image:alt" content="{c["imageAlt"]}">
  <meta name="twitter:title" content="{c["title"]}">
  <meta name="twitter:description" content="{c["desc"]}">
  <link rel="stylesheet" href="./style.css">
  <script type="application/ld+json">
{app_json(c, canon, lang)}
  </script>
  <script type="application/ld+json">
{faq_json(c)}
  </script>
  <script type="application/ld+json">
{crumb_json(c["home"], f"{SITE}/" if locale == "en" else f"{SITE}/{locale}/", canon)}
  </script>"""



def page_html(locale: str) -> str:
    c = page_copy(locale)
    canon = f"{SITE}/wordle/" if locale == "en" else f"{SITE}/{locale}/wordle/"
    hreflang = render_hreflang(game_hreflang_urls("wordle"), "  ")
    base = "" if locale == "en" else '  <base href="/wordle/">\n'
    hub = "../hub-bar.js" if locale == "en" else "../../hub-bar.js"
    hub_attrs = ""
    if locale != "en":
        hub_attrs = (
            f' data-hub-title="Wordle" data-hub-home="{SITE}/{locale}/"'
            f' data-hub-back-aria="{c["backAria"]}"'
        )
    i18n = ""
    if locale != "en":
        packed = ",\n    ".join(f"{key}: {js_string(val)}" for key, val in COPY[locale]["i18n"].items())
        i18n = f"""  <script>
    window.WORDLE_I18N = {{
    {packed}
    }};
  </script>
"""
    return f"""<!DOCTYPE html>
<html lang="{html_lang(locale)}">
<head>
{base}{hreflang}
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
{head_meta(c, locale, canon, html_lang(locale))}
</head>
<body>
  <div id="game">
    <header class="topbar">
      <button type="button" class="icon-btn" id="help-btn" aria-label="{c["help"]}">?</button>
      <div class="brand">
        <img class="brand-logo" src="./logo.png" width="42" height="42" alt="Wordle">
        <h1>Wordle</h1>
        <p class="puzzle-meta" id="puzzle-meta">{c["daily"]}</p>
      </div>
      <div class="top-actions">
        <button type="button" class="icon-btn" id="stats-btn" aria-label="{c["stats"]}">▦</button>
        <button type="button" class="icon-btn" id="settings-btn" aria-label="{c["settings"]}">⚙</button>
      </div>
    </header>

    <div class="mode-switch" role="tablist" aria-label="{c["mode"]}">
      <button type="button" class="mode-btn is-active" id="mode-daily" role="tab" aria-selected="true">{c["daily"]}</button>
      <button type="button" class="mode-btn" id="mode-practice" role="tab" aria-selected="false">{c["practice"]}</button>
    </div>

    <div id="board" role="grid" aria-label="{c["board"]}"></div>
    <p id="status" role="status" aria-live="polite"></p>

    <div id="end-panel" hidden>
      <p id="end-message"></p>
      <p id="countdown" class="countdown" hidden></p>
      <div class="end-actions">
        <button type="button" id="share-btn">{c["share"]}</button>
        <button type="button" id="practice-btn">{c["practice"]}</button>
      </div>
    </div>

    <div id="keyboard" aria-label="{c["keyboard"]}"></div>
  </div>

  <div class="modal" id="help-modal" hidden>
    <div class="dialog" role="dialog" aria-modal="true" aria-labelledby="help-title">
      <button type="button" class="dialog-close" data-close="help-modal" aria-label="{c["close"]}">×</button>
      <h2 id="help-title">{c["helpTitle"]}</h2>
      <p>{c["helpLead"]}</p>
      <div class="example" aria-hidden="true">
        <span class="ex correct">W</span><span class="ex">E</span><span class="ex">A</span><span class="ex">R</span><span class="ex">Y</span>
      </div>
      <p>{c["helpGreen"]}</p>
      <div class="example" aria-hidden="true">
        <span class="ex">P</span><span class="ex present">I</span><span class="ex">L</span><span class="ex">L</span><span class="ex">S</span>
      </div>
      <p>{c["helpYellow"]}</p>
      <div class="example" aria-hidden="true">
        <span class="ex">V</span><span class="ex">A</span><span class="ex absent">G</span><span class="ex">U</span><span class="ex">E</span>
      </div>
      <p>{c["helpGray"]}</p>
      <p>{c["helpNote"]}</p>
    </div>
  </div>

  <div class="modal" id="stats-modal" hidden>
    <div class="dialog" role="dialog" aria-modal="true" aria-labelledby="stats-title">
      <button type="button" class="dialog-close" data-close="stats-modal" aria-label="{c["close"]}">×</button>
      <h2 id="stats-title">{c["statsTitle"]}</h2>
      <div class="stat-row" id="stat-row"></div>
      <h3>{c["dist"]}</h3>
      <div id="dist" class="dist"></div>
      <p id="stats-countdown" class="countdown" hidden></p>
      <button type="button" id="stats-share" hidden>{c["share"]}</button>
    </div>
  </div>

  <div class="modal" id="settings-modal" hidden>
    <div class="dialog" role="dialog" aria-modal="true" aria-labelledby="settings-title">
      <button type="button" class="dialog-close" data-close="settings-modal" aria-label="{c["close"]}">×</button>
      <h2 id="settings-title">{c["settingsTitle"]}</h2>
      <label class="setting">
        <span>
          <strong>{c["hard"]}</strong>
          <small id="hard-note">{c["hardNote"]}</small>
        </span>
        <input type="checkbox" id="hard-toggle">
      </label>
      <label class="setting">
        <span>
          <strong>{c["contrast"]}</strong>
          <small>{c["contrastNote"]}</small>
        </span>
        <input type="checkbox" id="contrast-toggle">
      </label>
      <fieldset class="theme-set">
        <legend>{c["theme"]}</legend>
        <label><input type="radio" name="theme" value="system"> {c["system"]}</label>
        <label><input type="radio" name="theme" value="dark"> {c["dark"]}</label>
        <label><input type="radio" name="theme" value="light"> {c["light"]}</label>
      </fieldset>
    </div>
  </div>

{about_html(c, locale)}

{i18n}  <script src="./words.js"></script>
  <script src="./score.js"></script>
  <script src="./game.js"></script>
  <script src="{hub}"{hub_attrs}></script>
</body>
</html>
"""


def card_html(locale: str) -> str:
    c = COPY[locale]
    return f"""                                <a href="{SITE}/{locale}/wordle/" class="game-link-item" data-game-id="wordle">
                                    <span class="game-link-icon has-thumb" aria-hidden="true"><img class="game-thumb" src="../wordle/logo.png" alt=""></span>


                                    <div class="game-link-info">


                                        <h4>Wordle</h4>


                                        <p>{c["card"]}</p>


                                    </div>


                                </a>


"""


def patch_homepage(locale: str) -> None:
    path = ROOT / locale / "index.html"
    text = path.read_text(encoding="utf-8")
    if 'data-game-id="wordle"' not in text:
        marker = f'href="{SITE}/{locale}/nerdle/" class="game-link-item" data-game-id="nerdle"'
        idx = text.find(marker)
        if idx < 0:
            raise SystemExit(f"nerdle card missing in {path}")
        end = text.find("</a>", idx)
        if end < 0:
            raise SystemExit(f"nerdle card end missing in {path}")
        end += len("</a>")
        text = text[:end] + "\n\n\n" + card_html(locale) + text[end:]

    wordle_url = f"{SITE}/{locale}/wordle/"
    if f'"url": "{wordle_url}"' not in text:
        nerdle_url = f"{SITE}/{locale}/nerdle/"
        pattern = re.compile(
            r'("url": "' + re.escape(nerdle_url) + r'"\s*\n\s*\n\s*\},)',
            re.M,
        )
        match = pattern.search(text)
        if not match:
            raise SystemExit(f"nerdle json url missing in {path}")
        # Find the position number immediately above this nerdle url.
        before = text[: match.start()]
        pos_match = list(re.finditer(r'"position": (\d+)', before))
        if not pos_match:
            raise SystemExit(f"nerdle position missing in {path}")
        nerdle_pos = int(pos_match[-1].group(1))
        insert = (
            match.group(1)
            + "\n\n\n    {\n\n\n      \"@type\": \"ListItem\",\n\n\n      \"position\": "
            + str(nerdle_pos + 1)
            + ',\n\n\n      "url": "'
            + wordle_url
            + '"\n\n\n    },'
        )
        text = text[: match.start()] + insert + text[match.end() :]

        def bump(m: re.Match[str]) -> str:
            value = int(m.group(1))
            if value > nerdle_pos:
                return f'"position": {value + 1}'
            return m.group(0)

        # Bump later items in the same ItemList. The new Wordle item is already numbered.
        start = text.find(f'"url": "{wordle_url}"')
        list_end = text.find("</script>", start)
        item_end = text.find("},", start)
        head = text[: item_end + 2]
        body = text[item_end + 2 : list_end]
        body = re.sub(r'"position": (\d+)', bump, body)
        text = head + body + text[list_end:]

    path.write_text(text, encoding="utf-8")


def main() -> None:
    (ROOT / "wordle" / "index.html").write_text(page_html("en"), encoding="utf-8")
    print("wrote wordle/")
    for locale in LOCALES:
        dest = ROOT / locale / "wordle"
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(page_html(locale), encoding="utf-8")
        patch_homepage(locale)
        print(f"wrote {locale}/wordle/")
    for locale in ("en", *LOCALES):
        desc = page_copy(locale)["desc"]
        print(locale, "desc", len(desc))


if __name__ == "__main__":
    main()
