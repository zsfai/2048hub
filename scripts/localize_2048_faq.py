#!/usr/bin/env python3
"""Localize FAQ answers and game-about copy for 2048 games, and split hub ItemLists."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://2048hub.com"
LOCALES = ("ja", "es", "fr", "it", "pt", "de", "tr", "ko")

# First FAQ answer is still this English sentence on locale pages.
EN_ANSWERS = {
    "classic-2048": "Use arrow keys or swipe to slide every tile. Matching numbers merge into one; after each move a new 2 or 4 appears. Reach 2048 to win, then keep going.",
    "2048-cupcakes": "Same 4×4 merge rules as Classic 2048, with cupcake tiles instead of numbers.",
    "2048cupcakes-christmas": "A Christmas-themed cupcake 2048 puzzle with the same merge rules as Classic.",
    "2048-cats": "A themed 2048 game where tiles are cats ranked by nobility. Same merge rules as Classic 2048.",
    "2048-minecraft": "A Minecraft-themed 2048 reskin: merge blocks to climb the value ladder.",
    "2048-princess": "Swipe to merge matching tiles like Classic 2048; the art follows a princess theme.",
    "2048-remastered": "A remastered Classic 2048 build for browser play on 2048 Hub.",
    "doge-2048": "A Doge-meme themed 2048 merge game.",
    "taylor-swift-2048": "A fandom-themed 2048 reskin with Taylor Swift tile art.",
    "couch-2048": "A couch-themed 2048-style merge puzzle on 2048 Hub.",
    "hex-2048": "Tiles move on a hex grid instead of a square 4×4 board.",
    "flappy-2048": "A mashup: fly through pipes while merging numbered tiles.",
    "byd-cars": "A BYD-themed 2048 game: matching car tiles promote up a model ladder ending at Yangwang U9X.",
    "flower-field": "A gentle 2048 variant focused on blooms, messages, and a garden feel.",
    "card-2048": "Merge matching card values to reach 2048. Same idea as Classic, with card art.",
}

# Slugs whose rules match Classic, so the footer points at the localized how-to.
HOWTO = {
    "classic-2048",
    "2048-cupcakes",
    "2048cupcakes-christmas",
    "2048-cats",
    "2048-minecraft",
    "2048-princess",
    "2048-remastered",
    "doge-2048",
    "taylor-swift-2048",
    "byd-cars",
    "card-2048",
}
VARIANTS = {"hex-2048", "flappy-2048", "couch-2048", "flower-field"}

HOWTO_LABEL = {
    "ja": "2048の勝ち方",
    "es": "Cómo ganar en 2048",
    "fr": "Réussir au 2048",
    "it": "Come vincere a 2048",
}
VARIANT_LABEL = {
    "ja": "変種ガイド",
    "es": "Guía de variantes",
    "fr": "Guide des variantes",
    "it": "Guida alle varianti",
}

# h2, lead paragraph, FAQ answer. Lead replaces the whole first <p> in game-about.
COPY = {
    "classic-2048": {
        "ja": (
            "クラシック2048",
            "広告なしのクラシック2048です。タイルを滑らせ、同じ数字を合体させて2048を目指します。ダウンロードは不要です。基本は、最大のタイルを角に固定し、押す方向を二つに絞ることです。",
            "矢印キーかスワイプで、すべてのタイルをその方向へ動かします。同じ数字が隣り合うと1つに合体し、そのあと空いたマスに2か4が出ます。2048で勝ち、その後も続けられます。最大のタイルは角から動かさず、使う方向は二つだけにします。",
        ),
        "es": (
            "2048 clásico",
            "2048 clásico sin anuncios: desliza fichas, fusiona números iguales y llega a 2048. Sin descarga. La base es dejar la ficha mayor en una esquina y usar solo dos direcciones.",
            "Desliza con las flechas o el dedo. Las fichas iguales que se tocan se fusionan, y después aparece un 2 o un 4. Ganas en 2048 y puedes seguir. Mantén la ficha mayor en una esquina y usa solo dos direcciones.",
        ),
        "fr": (
            "2048 classique",
            "2048 classique sans publicité : glissez les tuiles, fusionnez les nombres égaux et atteignez 2048. Sans téléchargement. La base est de garder la plus grosse tuile dans un coin et de n’utiliser que deux directions.",
            "Glissez avec les flèches ou le doigt. Les tuiles égales qui se touchent fusionnent, puis un 2 ou un 4 apparaît. La victoire est à 2048, et la partie peut continuer. Gardez la plus grosse tuile dans un coin et n’utilisez que deux directions.",
        ),
        "it": (
            "2048 classico",
            "2048 classico senza pubblicità: fai scorrere le tessere, unisci i numeri uguali e arriva a 2048. Nessun download. La base è tenere la tessera più alta in un angolo e usare solo due direzioni.",
            "Scorri con le frecce o il dito. Le tessere uguali che si toccano si fondono, poi compare un 2 o un 4. Si vince a 2048 e si può continuare. Tieni la tessera più alta in un angolo e usa solo due direzioni.",
        ),
    },
    "2048-cupcakes": {
        "ja": (
            "2048カップケーキ",
            "数字の代わりにカップケーキの段階を合体させる2048です。ルールはクラシックと同じ4×4なので、角を固定する戦略がそのまま使えます。広告なし、ダウンロード不要です。",
            "クラシック2048と同じ4×4の合体ルールです。タイルがカップケーキの段階に替わるだけで、角に最大タイルを置き、二方向だけで進めるやり方は変わりません。",
        ),
        "es": (
            "2048 Cupcakes",
            "Un 2048 de cupcakes en una cuadrícula 4×4. Las reglas son las del clásico, así que la estrategia de la esquina sigue valiendo. Sin anuncios ni descarga.",
            "Las mismas reglas de fusión 4×4 que el 2048 clásico. Solo cambian las fichas, que son niveles de cupcake. La esquina fija y las dos direcciones siguen siendo el plan.",
        ),
        "fr": (
            "2048 Cupcakes",
            "Un 2048 de cupcakes sur une grille 4×4. Les règles sont celles du classique, donc la stratégie du coin reste valable. Sans publicité ni téléchargement.",
            "Mêmes règles de fusion 4×4 que le 2048 classique. Seules les tuiles changent : ce sont des paliers de cupcakes. Le coin fixe et les deux directions restent le plan.",
        ),
        "it": (
            "2048 Cupcakes",
            "Un 2048 di cupcake su una griglia 4×4. Le regole sono quelle del classico, quindi la strategia dell’angolo resta valida. Senza pubblicità né download.",
            "Stesse regole di fusione 4×4 del 2048 classico. Cambiano solo le tessere, che sono livelli di cupcake. L’angolo fisso e le due direzioni restano il piano.",
        ),
    },
    "2048cupcakes-christmas": {
        "ja": (
            "クリスマスの2048カップケーキ",
            "祝祭の絵柄が付いたカップケーキ2048です。合体ルールはクラシックと同じです。広告なし、ダウンロード不要です。",
            "クリスマス仕様のカップケーキ2048で、合体ルールはクラシックと同じです。見た目が変わっても、角と二方向のやり方はそのまま使えます。",
        ),
        "es": (
            "2048 Cupcakes de Navidad",
            "Un 2048 de cupcakes con tema navideño y las mismas reglas de fusión que el clásico. Sin descarga.",
            "Es un 2048 de cupcakes navideño con las mismas reglas que el clásico. El tema no cambia la estrategia de la esquina.",
        ),
        "fr": (
            "2048 Cupcakes de Noël",
            "Un 2048 de cupcakes au thème de Noël, avec les mêmes règles de fusion que le classique. Sans téléchargement.",
            "C’est un 2048 de cupcakes de Noël avec les mêmes règles que le classique. Le thème ne change pas la stratégie du coin.",
        ),
        "it": (
            "2048 Cupcakes di Natale",
            "Un 2048 di cupcake a tema natalizio, con le stesse regole di fusione del classico. Senza download.",
            "È un 2048 di cupcake natalizi con le stesse regole del classico. Il tema non cambia la strategia dell’angolo.",
        ),
    },
    "2048-cats": {
        "ja": (
            "2048キャッツ",
            "路地の子猫からロイヤルキャットまで、猫の階級を合体させる2048です。ルールはクラシックと同じです。ダウンロード不要です。",
            "タイルは身分の違う猫です。合体ルールはクラシック2048と同じなので、最大の猫は角に固定し、方向は二つに絞ります。",
        ),
        "es": (
            "2048 Cats",
            "Fusiona gatos por rango, del callejero al gato real. Las reglas son las del 2048 clásico. Sin descarga.",
            "Las fichas son gatos ordenados por nobleza. Las reglas de fusión son las del clásico: esquina fija y dos direcciones.",
        ),
        "fr": (
            "2048 Cats",
            "Fusionnez des chats par rang, du chaton de ruelle au chat royal. Les règles sont celles du 2048 classique. Sans téléchargement.",
            "Les tuiles sont des chats classés par noblesse. Les règles de fusion sont celles du classique : coin fixe et deux directions.",
        ),
        "it": (
            "2048 Cats",
            "Unisci gatti per rango, dal gattino di strada al gatto reale. Le regole sono quelle del 2048 classico. Senza download.",
            "Le tessere sono gatti ordinati per nobiltà. Le regole di fusione sono quelle del classico: angolo fisso e due direzioni.",
        ),
    },
    "2048-minecraft": {
        "ja": (
            "2048マインクラフト",
            "数字の代わりにブロックを合体させる2048です。盤面とルールはクラシックと同じです。ブラウザで無料です。",
            "マインクラフト風のブロックを上位の素材へ合体させます。盤はクラシックと同じ4×4なので、角を固定する戦略が使えます。",
        ),
        "es": (
            "2048 Minecraft",
            "Un 2048 donde los números son bloques. La cuadrícula y las reglas son las del clásico. Gratis en el navegador.",
            "Fusiona bloques al estilo Minecraft para subir de material. El tablero es el 4×4 clásico, así que la esquina sigue sirviendo.",
        ),
        "fr": (
            "2048 Minecraft",
            "Un 2048 où les nombres sont des blocs. La grille et les règles sont celles du classique. Gratuit dans le navigateur.",
            "Fusionnez des blocs façon Minecraft pour monter en matériau. Le plateau est le 4×4 classique, donc le coin reste valable.",
        ),
        "it": (
            "2048 Minecraft",
            "Un 2048 in cui i numeri sono blocchi. La griglia e le regole sono quelle del classico. Gratis nel browser.",
            "Unisci blocchi in stile Minecraft per salire di materiale. La tavola è il 4×4 classico, quindi l’angolo resta valido.",
        ),
    },
    "2048-princess": {
        "ja": (
            "2048プリンセス",
            "ピンクの絵柄でプリンセスを集める2048です。スライドと合体はクラシックと同じです。無料で、ダウンロードは不要です。",
            "クラシック2048と同じように、揃ったタイルを合体させます。絵がプリンセスなだけで、角と二方向のやり方は変わりません。",
        ),
        "es": (
            "2048 Princess",
            "Un 2048 de tema rosa en el que desbloqueas princesas. El deslizamiento y la fusión son los del clásico. Sin descarga.",
            "Se fusionan fichas iguales como en el clásico. El arte es de princesas; la estrategia de la esquina no cambia.",
        ),
        "fr": (
            "2048 Princess",
            "Un 2048 au thème rose où l’on débloque des princesses. Le glissement et la fusion sont ceux du classique. Sans téléchargement.",
            "On fusionne des tuiles égales comme dans le classique. L’art est celui des princesses ; la stratégie du coin ne change pas.",
        ),
        "it": (
            "2048 Princess",
            "Un 2048 a tema rosa in cui si sbloccano principesse. Scorrimento e fusione sono quelli del classico. Senza download.",
            "Si fondono tessere uguali come nel classico. I disegni sono di principesse; la strategia dell’angolo non cambia.",
        ),
    },
    "2048-remastered": {
        "ja": (
            "2048リマスター",
            "クラシック2048に、戻す操作を足した練習用の版です。ルール自体は同じです。無料、ダウンロード不要です。",
            "ブラウザ向けに整えたクラシック2048です。戻すで悪い一手を確認できます。数える対局は、戻すのないクラシックで同じ角を守ってください。",
        ),
        "es": (
            "2048 Remastered",
            "El 2048 clásico con mejor acabado y deshacer, para practicar. Las reglas de fusión no cambian. Sin descarga.",
            "Es un 2048 clásico preparado para el navegador, con deshacer. Úsalo para ver por qué falló un deslizamiento y luego juega al clásico sin deshacer.",
        ),
        "fr": (
            "2048 Remastered",
            "Le 2048 classique avec une finition plus soignée et une annulation, pour s’entraîner. Les règles de fusion ne changent pas. Sans téléchargement.",
            "C’est un 2048 classique adapté au navigateur, avec annulation. Servez-vous-en pour comprendre un mauvais coup, puis jouez au classique sans annulation.",
        ),
        "it": (
            "2048 Remastered",
            "Il 2048 classico con una finitura più curata e l’annulla, per allenarsi. Le regole di fusione non cambiano. Senza download.",
            "È un 2048 classico pronto per il browser, con annulla. Usalo per capire una mossa sbagliata, poi gioca al classico senza annulla.",
        ),
    },
    "doge-2048": {
        "ja": (
            "Doge 2048",
            "ミームのDogeタイルを合体させる2048です。ルールはクラシックと同じです。ブラウザで無料です。",
            "Dogeの絵柄が付いた2048です。合体のルールはクラシックと同じなので、角を固定し、方向は二つにします。",
        ),
        "es": (
            "Doge 2048",
            "Un 2048 con fichas del meme Doge. Las reglas son las del clásico. Gratis en el navegador.",
            "Es un 2048 con el meme Doge. La fusión es la del clásico: esquina fija y dos direcciones.",
        ),
        "fr": (
            "Doge 2048",
            "Un 2048 avec les tuiles du mème Doge. Les règles sont celles du classique. Gratuit dans le navigateur.",
            "C’est un 2048 au mème Doge. La fusion est celle du classique : coin fixe et deux directions.",
        ),
        "it": (
            "Doge 2048",
            "Un 2048 con le tessere del meme Doge. Le regole sono quelle del classico. Gratis nel browser.",
            "È un 2048 con il meme Doge. La fusione è quella del classico: angolo fisso e due direzioni.",
        ),
    },
    "taylor-swift-2048": {
        "ja": (
            "Taylor Swift 2048",
            "時代やアルバムの絵柄でタイルを合体させる2048です。配置はクラシックと同じです。無料、ダウンロード不要です。",
            "Taylor Swiftを題材にしたリスキンです。盤と合体はクラシック2048と同じなので、角の戦略が使えます。",
        ),
        "es": (
            "Taylor Swift 2048",
            "Un 2048 con arte de eras y álbumes. El tablero es el del clásico. Sin descarga.",
            "Es un tema de Taylor Swift. La disposición y la fusión son las del 2048 clásico, así que la esquina sigue siendo el plan.",
        ),
        "fr": (
            "Taylor Swift 2048",
            "Un 2048 avec des visuels d’ères et d’albums. Le plateau est celui du classique. Sans téléchargement.",
            "C’est un thème Taylor Swift. La disposition et la fusion sont celles du 2048 classique, donc le coin reste le plan.",
        ),
        "it": (
            "Taylor Swift 2048",
            "Un 2048 con i disegni di ere e album. La tavola è quella del classico. Senza download.",
            "È un tema Taylor Swift. Disposizione e fusione sono quelle del 2048 classico, quindi l’angolo resta il piano.",
        ),
    },
    "couch-2048": {
        "ja": (
            "カウチ2048",
            "ピースを落として積み、2048へ合体させるパズルです。スワイプ版とは操作が違います。ブラウザで無料です。",
            "ソファを題材にした合体パズルです。四方向スワイプではなく、落とす列を選びます。大きいピースは決めた端の列へ寄せてください。",
        ),
        "es": (
            "Couch 2048",
            "Un puzzle de piezas que se apilan y fusionan hacia 2048. No se juega con los cuatro deslizamientos del clásico. Gratis en el navegador.",
            "Es un puzzle de fusión al estilo 2048, pero sueltas piezas en columnas. Elige una columna de destino y deja caer hacia ella las piezas altas.",
        ),
        "fr": (
            "Couch 2048",
            "Un puzzle de pièces à empiler et à fusionner vers 2048. Ce n’est pas le glissement à quatre directions du classique. Gratuit dans le navigateur.",
            "C’est un puzzle de fusion dans l’esprit de 2048, mais on lâche des pièces dans des colonnes. Choisissez une colonne d’arrivée et envoyez-y les grosses pièces.",
        ),
        "it": (
            "Couch 2048",
            "Un puzzle di pezzi da impilare e unire verso 2048. Non si gioca con i quattro swipe del classico. Gratis nel browser.",
            "È un puzzle di fusione nello spirito di 2048, ma i pezzi si lasciano cadere nelle colonne. Scegli una colonna di arrivo e mandaci i pezzi alti.",
        ),
    },
    "hex-2048": {
        "ja": (
            "ヘックス2048",
            "六角形の盤で数字を合体させます。四角い4×4の角戦略は、そのままでは使えません。ブラウザで無料です。",
            "マスは六角形で、動く方向は六つです。クラシックの角は存在しないので、最大の塊は縁に置き、中央へ押し込まないようにします。有効な手では新しいタイルが複数出ます。",
        ),
        "es": (
            "Hex 2048",
            "Fusiona números en un tablero hexagonal. La estrategia de la esquina del 4×4 no se traslada tal cual. Gratis en el navegador.",
            "Las fichas se mueven en un hexágono, no en un 4×4. No hay esquina estable: mantén el grupo mayor en un borde y no lo empujes al centro.",
        ),
        "fr": (
            "Hex 2048",
            "Fusionnez des nombres sur un plateau hexagonal. La stratégie du coin du 4×4 ne se transpose pas telle quelle. Gratuit dans le navigateur.",
            "Les tuiles bougent sur un hexagone, pas sur un 4×4. Il n’y a pas de coin stable : gardez le plus gros groupe sur un bord et ne le poussez pas au centre.",
        ),
        "it": (
            "Hex 2048",
            "Unisci numeri su una tavola esagonale. La strategia dell’angolo del 4×4 non si trasferisce così com’è. Gratis nel browser.",
            "Le tessere si muovono su un esagono, non su un 4×4. Non c’è un angolo stabile: tieni il gruppo più grande su un bordo e non spingerlo al centro.",
        ),
    },
    "flappy-2048": {
        "ja": (
            "Flappy 2048",
            "パイプを避けながら、数字タイルを合体させる複合パズルです。当たっても、盤が埋まっても負けです。ブラウザで無料、ダウンロード不要です。",
            "Flappy Birdの飛行と2048の合体を同時にやります。先に高さを安定させ、通路が開いているときに小さいタイルを合体させて空きマスを残します。",
        ),
        "es": (
            "Flappy 2048",
            "Esquiva tubos y fusiona fichas a la vez. Pierdes si chocas o si el tablero se llena. Sin descarga.",
            "Es una mezcla: vuelas entre tubos mientras fusionas números. Estabiliza la altura primero y fusiona las fichas pequeñas cuando el hueco esté abierto.",
        ),
        "fr": (
            "Flappy 2048",
            "Évitez les tuyaux tout en fusionnant des tuiles. Vous perdez en touchant un tuyau ou si la grille se remplit. Sans téléchargement.",
            "C’est un mélange : voler entre les tuyaux et fusionner des nombres. Stabilisez l’altitude d’abord, puis fusionnez les petites tuiles quand le passage est ouvert.",
        ),
        "it": (
            "Flappy 2048",
            "Schiva i tubi e unisci le tessere insieme. Si perde urtando un tubo o se la griglia si riempie. Senza download.",
            "È un mix: voli tra i tubi mentre unisci i numeri. Stabilizza prima la quota, poi fondi le tessere piccole quando il varco è aperto.",
        ),
    },
    "byd-cars": {
        "ja": (
            "2048 BYD Cars",
            "BYDの車種タイルを、Seagullから仰望U9Xへ合体させる2048です。ルールはクラシックと同じで、広告はありません。",
            "揃った車種タイルが上位モデルへ進みます。到達点は仰望U9Xです。盤はクラシックと同じなので、角を固定する戦略が使えます。",
        ),
        "es": (
            "2048 BYD Cars",
            "Fusiona modelos BYD, de Seagull hacia Yangwang U9X. Las reglas son las del clásico y no hay anuncios.",
            "Las fichas de coches iguales suben en la gama hasta Yangwang U9X. El tablero es el del clásico, así que la esquina sigue siendo el plan.",
        ),
        "fr": (
            "2048 BYD Cars",
            "Fusionnez des modèles BYD, de Seagull jusqu’à Yangwang U9X. Les règles sont celles du classique, sans publicité.",
            "Les tuiles de voitures égales montent dans la gamme jusqu’à Yangwang U9X. Le plateau est celui du classique, donc le coin reste le plan.",
        ),
        "it": (
            "2048 BYD Cars",
            "Unisci modelli BYD, da Seagull fino a Yangwang U9X. Le regole sono quelle del classico e non ci sono annunci.",
            "Le tessere auto uguali salgono nella gamma fino a Yangwang U9X. La tavola è quella del classico, quindi l’angolo resta il piano.",
        ),
    },
    "flower-field": {
        "ja": (
            "2048花野",
            "種を合体させて花を咲かせ、花の言葉を集める2048です。合体の基本は同じで、一定の段階に初めて到達したときだけ短い記録が残ります。ダウンロード不要です。",
            "スライドと合体、2と4の出現はクラシックに近いです。違いは、段階に初めて着いたときに花の記録が一度だけ入ることです。落ち着いて育てたいときに向いています。",
        ),
        "es": (
            "2048 Flower Field",
            "Fusiona semillas en flores y recoge mensajes. La fusión base es la del 2048, con un aviso la primera vez que alcanzas ciertos niveles. Sin descarga.",
            "Deslizar, fusionar y los 2/4 se parecen al clásico. La diferencia es un mensaje breve la primera vez que llegas a un nivel. Sirve si quieres una partida más calmada.",
        ),
        "fr": (
            "2048 Flower Field",
            "Fusionnez des graines en fleurs et collectez des messages. La fusion de base est celle du 2048, avec une note la première fois que vous atteignez certains paliers. Sans téléchargement.",
            "Glisser, fusionner et les 2/4 restent proches du classique. La différence est un court message la première fois qu’un palier est atteint. Utile pour une partie plus calme.",
        ),
        "it": (
            "2048 Flower Field",
            "Unisci semi in fiori e raccogli messaggi. La fusione di base è quella di 2048, con una nota la prima volta che raggiungi certi livelli. Senza download.",
            "Swipe, fusione e i 2/4 restano vicini al classico. La differenza è un breve messaggio la prima volta che raggiungi un livello. Va bene per una partita più calma.",
        ),
    },
    "card-2048": {
        "ja": (
            "カード2048",
            "同じ数字のカードを合体させて2048を目指します。考え方はクラシックと同じです。ブラウザで無料です。",
            "同じ数字のカードを合わせて合体させ、2048を目指します。絵がカードでも、最大のカードは角に固定します。",
        ),
        "es": (
            "Cards 2048",
            "Fusiona cartas del mismo valor hasta 2048. La idea es la del clásico. Gratis en el navegador.",
            "Une cartas del mismo número para llegar a 2048. Aunque el arte sea de cartas, la ficha mayor se queda en una esquina.",
        ),
        "fr": (
            "Cards 2048",
            "Fusionnez des cartes de même valeur jusqu’à 2048. L’idée est celle du classique. Gratuit dans le navigateur.",
            "Assemblez des cartes du même nombre pour atteindre 2048. Même avec un art de cartes, la plus grosse tuile reste dans un coin.",
        ),
        "it": (
            "Cards 2048",
            "Unisci carte dello stesso valore fino a 2048. L’idea è quella del classico. Gratis nel browser.",
            "Unisci carte con lo stesso numero per arrivare a 2048. Anche con i disegni delle carte, la tessera più alta resta in un angolo.",
        ),
    },
}

JA_DESCRIPTIONS = {
    "flappy-2048/index.html": "パイプを避けながら数字タイルを合体させる、Flappy Birdと2048の複合パズル。ブラウザで無料、ダウンロード不要。",
    "8-puzzle/index.html": "1から8のタイルを並べ替える古典的な3×3スライドパズル。シャッフル、リセット、タイマー付き。ブラウザで無料。",
    "parity/index.html": "白黒のタイルを反転し、各レベルの目標の数に合わせる数字パズル。ブラウザで無料。",
    "xx142-b2exe/index.html": "制限時間内に記憶コアを目指すハッキング風パズル。ブラウザで無料、ダウンロード不要。",
}

ARCADE = {
    "volley-random-unblocked",
    "basket-random-unblocked",
    "basketball-legends-unblocked",
    "boxing-random-unblocked",
    "monkey-mart",
    "breakout",
    "chromedino",
    "geometrydash",
    "pacman-3d",
    "captaincallisto",
    "blackholesquare",
    "xx142-b2exe",
}
from locale_wave2 import (
    FAQ_COPY,
    HOWTO_LABEL as HOWTO_LABEL_WAVE,
    LIST_NAMES as LIST_NAMES_WAVE,
    VARIANT_LABEL as VARIANT_LABEL_WAVE,
)

LIST_NAMES = {
    "en": ("2048 and number puzzles on 2048 Hub", "Other arcade games on 2048 Hub"),
    "ja": ("2048 Hubの2048と数字パズル", "2048 Hubのその他のアーケード"),
    "es": ("2048 y puzles numéricos en 2048 Hub", "Otros arcade en 2048 Hub"),
    "fr": ("2048 et puzzles numériques sur 2048 Hub", "Autres jeux d’arcade sur 2048 Hub"),
    "it": ("2048 e puzzle numerici su 2048 Hub", "Altri arcade su 2048 Hub"),
}
for _slug, _packs in FAQ_COPY.items():
    COPY.setdefault(_slug, {}).update(_packs)
HOWTO_LABEL.update(HOWTO_LABEL_WAVE)
VARIANT_LABEL.update(VARIANT_LABEL_WAVE)
LIST_NAMES.update(LIST_NAMES_WAVE)


def guide_links(loc: str, slug: str) -> str:
    parts = []
    if slug in HOWTO or slug == "classic-2048":
        parts.append(
            f'<a href="{SITE}/{loc}/guides/how-to-beat-2048/">{HOWTO_LABEL[loc]}</a>'
        )
    if slug in VARIANTS or slug == "classic-2048":
        parts.append(
            f'<a href="{SITE}/{loc}/guides/10-2048-variants-2026/">{VARIANT_LABEL[loc]}</a>'
        )
    return " · ".join(parts)


def patch_game(loc: str, slug: str) -> None:
    path = ROOT / loc / slug / "index.html"
    if not path.is_file():
        print("missing", loc, slug)
        return
    text = path.read_text(encoding="utf-8")
    h2, lead, answer = COPY[slug][loc]
    old = EN_ANSWERS[slug]
    if old in text:
        text = text.replace(old, answer)
    elif answer not in text:
        # card-2048 ja already had a Japanese answer; still refresh about block if present
        print("answer not found", loc, slug)

    def repl_h2(m: re.Match) -> str:
        return m.group(1) + h2 + m.group(3)

    about_cls = r'class="(?:geo-seo|game-about)"'
    text2, n_h2 = re.subn(
        rf'({about_cls}[^>]*>\s*<h2[^>]*>)(.*?)(</h2>)',
        repl_h2,
        text,
        count=1,
        flags=re.S,
    )
    if n_h2:
        text = text2
        text2, n_p = re.subn(
            rf'({about_cls}[^>]*>.*?</h2>\s*)<p>.*?</p>',
            lambda m: m.group(1) + "<p>" + lead + "</p>",
            text,
            count=1,
            flags=re.S,
        )
        if n_p:
            text = text2
    links = guide_links(loc, slug)
    if links and f"/{loc}/guides/how-to-beat-2048/" not in text and f"/{loc}/guides/10-2048-variants-2026/" not in text:
        text2, n_link = re.subn(
            r'(<p style="margin-top:12px;font-size:0\.9rem;">)',
            r"\1" + links + " · ",
            text,
            count=1,
        )
        if n_link:
            text = text2
        else:
            print("no footer p", loc, slug)
    path.write_text(text, encoding="utf-8")
    print("patched", loc, slug, "h2" if n_h2 else "no-about")


def patch_ja_descriptions() -> None:
    for rel, desc in JA_DESCRIPTIONS.items():
        path = ROOT / "ja" / rel
        text = path.read_text(encoding="utf-8")
        new, n = re.subn(
            r'(<meta[^>]*name="description"[^>]*content=")([^"]*)(")',
            lambda m: m.group(1) + desc + m.group(3),
            text,
            count=1,
        )
        if n != 1:
            new, n = re.subn(
                r'(<meta[^>]*content=")([^"]*)("[^>]*name="description")',
                lambda m: m.group(1) + desc + m.group(3),
                text,
                count=1,
            )
        if n != 1:
            print("desc miss", rel)
            continue
        path.write_text(new, encoding="utf-8")
        print("desc", rel)


def split_item_lists() -> None:
    homes = {
        "en": ROOT / "index.html",
        "ja": ROOT / "ja" / "index.html",
        "es": ROOT / "es" / "index.html",
        "fr": ROOT / "fr" / "index.html",
        "it": ROOT / "it" / "index.html",
    }
    for loc, path in homes.items():
        text = path.read_text(encoding="utf-8")
        m = re.search(
            r'<script type="application/ld\+json">\s*(\{[^<]*?"@type": "ItemList".*?\})\s*</script>',
            text,
            flags=re.S,
        )
        if not m:
            print("no itemlist", loc)
            continue
        data = json.loads(m.group(1))
        urls = [item["url"] for item in data["itemListElement"]]
        puzzles, arcade = [], []
        for url in urls:
            slug = url.rstrip("/").split("/")[-1]
            (arcade if slug in ARCADE else puzzles).append(url)
        blocks = []
        for name, group in zip(LIST_NAMES[loc], (puzzles, arcade)):
            payload = {
                "@context": "https://schema.org",
                "@type": "ItemList",
                "name": name,
                "itemListElement": [
                    {"@type": "ListItem", "position": i, "url": url}
                    for i, url in enumerate(group, start=1)
                ],
            }
            blocks.append(
                '<script type="application/ld+json">\n'
                + json.dumps(payload, ensure_ascii=False, indent=2)
                + "\n  </script>"
            )
        text = text[: m.start()] + "\n".join(blocks) + text[m.end() :]
        path.write_text(text, encoding="utf-8")
        print("lists", loc, len(puzzles), len(arcade))


def main() -> None:
    locales = LOCALES
    for arg in sys.argv:
        if arg.startswith("--only="):
            locales = tuple(part for part in arg.split("=", 1)[1].split(",") if part)
    for slug in COPY:
        for loc in locales:
            patch_game(loc, slug)
    if locales == LOCALES:
        patch_ja_descriptions()
        split_item_lists()


if __name__ == "__main__":
    main()
