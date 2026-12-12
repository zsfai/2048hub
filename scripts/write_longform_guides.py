#!/usr/bin/env python3
"""Write ja/es/fr/it long-form guides that match the English article structure."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://2048hub.com"
LOCALES = ("ja", "es", "fr", "it")

OG_LOCALE = {"ja": "ja_JP", "es": "es_ES", "fr": "fr_FR", "it": "it_IT"}


def hrefs(slug: str) -> str:
    paths = {
        "en": f"{SITE}/guides/{slug}/",
        "ja": f"{SITE}/ja/guides/{slug}/",
        "es": f"{SITE}/es/guides/{slug}/",
        "fr": f"{SITE}/fr/guides/{slug}/",
        "it": f"{SITE}/it/guides/{slug}/",
    }
    lines = [f'  <link rel="alternate" hreflang="{k}" href="{v}">' for k, v in paths.items()]
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{paths["en"]}">')
    return "\n".join(lines)


def game(loc: str, slug: str) -> str:
    if slug == "out-of-control-ark":
        return f"{SITE}/out-of-control-ark/"
    return f"{SITE}/{loc}/{slug}/"


def guide(loc: str, slug: str) -> str:
    return f"{SITE}/{loc}/guides/{slug}/"


def page(loc: str, slug: str, title: str, desc: str, h1: str, deck: str, read: str, body: str, faq: list[tuple[str, str]], crumb: str) -> str:
    url = f"{SITE}/{loc}/guides/{slug}/"
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "url": url,
        "inLanguage": loc,
        "author": {"@type": "Organization", "name": "2048 Hub"},
        "publisher": {"@type": "Organization", "name": "2048 Hub", "url": f"{SITE}/"},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
    }
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faq
        ],
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": crumb, "item": f"{SITE}/{loc}/"},
            {"@type": "ListItem", "position": 2, "name": title, "item": url},
        ],
    }
    faq_html = "".join(f'<div class="faq-item"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>' for q, a in faq)
    return f"""<!DOCTYPE html>
<html lang="{loc}">
<head>
{hrefs(slug)}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | 2048 Hub</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(h1)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{OG_LOCALE[loc]}">
<meta property="og:image" content="{SITE}/og-image.png">
<link rel="icon" href="../../../favicon.svg">
<link rel="stylesheet" href="../../../guides/_shared/article.css">
<script type="application/ld+json">
{json.dumps(article_ld, ensure_ascii=False, indent=2)}
</script>
<script type="application/ld+json">
{json.dumps(faq_ld, ensure_ascii=False, indent=2)}
</script>
<script type="application/ld+json">
{json.dumps(crumbs, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<nav class="site-nav"><a href="{SITE}/{loc}/">← {html.escape(crumb)}</a></nav>
<article>
<header class="article-header">
<p class="eyebrow">2048 Hub</p>
<h1>{html.escape(h1)}</h1>
<p class="deck">{html.escape(deck)}</p>
<div class="meta"><time datetime="2026-06-13">2026-06-13</time><span>{html.escape(read)}</span></div>
</header>
{body}
<section class="faq"><h2>FAQ</h2>{faq_html}</section>
</article>
</body>
</html>
"""


def sec(h2: str, inner: str) -> str:
    return f'<section class="prose-section"><h2>{h2}</h2>{inner}</section>'


def card(label: str, num: str, icon: str, name: str, url: str, tag: str, paras: list[str], detail: str) -> str:
    ps = "".join(f"<p>{p}</p>" for p in paras)
    return (
        f'<section class="game-card"><span class="variant-label">{label}</span>'
        f'<h2><span class="num">{num}</span><span class="game-icon">{icon}</span> '
        f'<a href="{url}">{html.escape(name)}</a></h2>'
        f'<p class="tagline">{tag}</p>{ps}<p class="detail">{detail}</p></section>'
    )


def write_howto() -> None:
    packs = {
        "ja": {
            "title": "2048の勝ち方：角を固定し、二方向だけで進める",
            "desc": "2048タイルまでの手順。角の固定、二方向、単調な並び、512で崩れやすいミスを具体的に説明します。",
            "h1": "2048の勝ち方",
            "deck": "2048は、1024を二つ合わせて作るタイルです。運のスポーンを待つゲームではなく、盤面の規律です。失敗の多くは、最大タイルが角から外れ、方向がばらけ、小さいタイルがマスを塞ぐところから始まります。",
            "read": "7分",
            "crumb": "2048 Hub",
            "faq": [
                ("毎回クリアできますか？", "できません。空きマスへの出現はランダムなので、上手くても詰む盤面があります。戦略は一局の必勝ではなく、多くの対局での成功率を上げます。"),
                ("左下と右下、どちらが良いですか？", "どちらでも構いません。左下なら下と左、右下なら下と右に固定します。角の左右より、毎回同じ組を守ることの方が重要です。"),
                ("初めて2048に到達するまで何局かかりますか？", "二方向が身につくまで数局から数十局です。角を動かさないことが習慣になると、簡単ではないものの、2048は繰り返し狙えます。"),
            ],
        },
        "es": {
            "title": "Cómo ganar en 2048: esquina fija y solo dos direcciones",
            "desc": "Guía práctica para llegar a la ficha 2048: anclar la esquina, jugar en dos direcciones y evitar los errores que cortan la partida antes de 512.",
            "h1": "Cómo ganar en 2048",
            "deck": "Ganar suele significar fusionar dos fichas de 1024. No depende de una aparición afortunada, sino del orden del tablero. La mayoría de partidas mueren igual: la ficha mayor sale de la esquina, las direcciones se vuelven aleatorias y las fichas pequeñas tapan el hueco.",
            "read": "7 min",
            "crumb": "2048 Hub",
            "faq": [
                ("¿Se puede ganar siempre?", "No. La casilla nueva es aleatoria y algunos tableros se cierran aunque juegues bien. La estrategia sube tu tasa de victorias, no garantiza cada partida."),
                ("¿Esquina inferior izquierda o derecha?", "Las dos valen. Empareja izquierda con Abajo + Izquierda, o derecha con Abajo + Derecha. Importa más no cambiar de esquina a mitad de partida."),
                ("¿Cuánto tarda la primera 2048?", "Desde unos intentos hasta varias decenas, hasta que el hábito de dos direcciones sale solo. Luego 2048 se repite: no es fácil, pero es alcanzable."),
            ],
        },
        "fr": {
            "title": "Réussir au 2048 : coin fixe et deux directions",
            "desc": "Guide concret pour la tuile 2048 : ancrer un coin, jouer dans deux directions, et éviter les erreurs qui arrêtent la partie avant 512.",
            "h1": "Réussir au 2048",
            "deck": "Gagner, c’est fusionner deux tuiles 1024. Ce n’est pas une question de spawn chanceux, c’est une discipline de plateau. La plupart des parties meurent de la même façon : la plus grosse tuile quitte son coin, les directions deviennent aléatoires, et les petites tuiles bouchent la grille.",
            "read": "7 min",
            "crumb": "2048 Hub",
            "faq": [
                ("Peut-on gagner à chaque partie ?", "Non. L’apparition aléatoire rend certaines grilles injouables. La stratégie augmente le taux de réussite sur beaucoup de parties, pas chaque session."),
                ("Coin bas gauche ou bas droit ?", "Les deux conviennent. Bas + Gauche pour le coin gauche, Bas + Droite pour le coin droit. La constance compte plus que le côté choisi."),
                ("Combien de temps pour une première 2048 ?", "De quelques essais à plusieurs dizaines, le temps que les deux directions deviennent automatiques. Ensuite 2048 reste difficile, mais reproductible."),
            ],
        },
        "it": {
            "title": "Come vincere a 2048: angolo fisso e due direzioni",
            "desc": "Guida pratica alla tessera 2048: ancorare l’angolo, giocare in due direzioni ed evitare gli errori che chiudono la partita prima di 512.",
            "h1": "Come vincere a 2048",
            "deck": "Vincere di solito significa unire due tessere da 1024. Non è fortuna sul nuovo numero: è ordine sulla griglia. Le partite perse finiscono allo stesso modo: la tessera più alta esce dall’angolo, le direzioni diventano casuali e le tessere piccole intasano il campo.",
            "read": "7 min",
            "crumb": "2048 Hub",
            "faq": [
                ("Si vince ogni volta?", "No. La casella nuova è casuale e alcune griglie diventano perse anche con una buona tecnica. La strategia alza la percentuale di vittorie, non ogni singola partita."),
                ("Angolo in basso a sinistra o a destra?", "Vanno bene entrambi. Basso + sinistra, oppure basso + destra. Conta restare sulla stessa coppia per tutta la partita."),
                ("Quanto ci vuole per la prima 2048?", "Da pochi tentativi a varie decine, finché le due direzioni diventano automatiche. Poi 2048 non è facile, ma è ripetibile."),
            ],
        },
    }
    bodies = {
        "ja": [
            sec("実際にやっていること", f"<p>クラシック2048は4×4です。スワイプすると、その方向へタイルが端まで動き、同じ数字が隣り合うと1回だけ合体します。成功した手のあと、空いたマスに2（約90%）か4が出ます。動ける手がなくなったら負けです。</p><p>「You win!」は2048で出ますが、その後も4096や8192を続けられます。核は同じです。まず2048を作り、そのあと数字を伸ばします。練習は<a href=\"{game('ja','classic-2048')}\">クラシック2048</a>で。</p>"),
            sec("角を固定する", "<p>角を一つ決め、最大タイルをそこに置き続けます。多くの人は右下か左下です。合体は常にその角へ向かわせ、角から離す方向には出しません。</p><ul><li><strong>下 + 右</strong> — 右下を固定</li><li><strong>下 + 左</strong> — 左下を固定</li></ul><p>右下を選んだときの上方向は、角からタイルを引き剥がします。焦った一度の上で、512がずれて長い手順が崩れます。その方向は例外であり、普段は使いません。</p>"),
            sec("単調な蛇を作る", "<p>角に沿った辺では、数字が階段状に下がるようにします。角に2048、その隣に1024、512、256、内側はさらに小さい、という並びです。蛇、または単調な列と呼ばれます。</p><p>一方向に大小が揃っていると、次の合体先が明らかです。中央に大きなタイルが浮くと、分割と詰まりが起きます。新しい2や4は、角を動かさずにいつか合流できる場所が必要です。</p><p>スワイプの前に、その手が蛇を保つかだけを見ます。今合体できても辺の順番が崩れるなら、その手はたいてい誤りです。</p>"),
            sec("中盤は空きマスが資源", "<p>序盤は空きが多く、悪い出現も吸収できます。負けやすいのは盤に256から1024がある中盤です。空きが減り、悪い1マスを直すのに三手がかかることがあります。</p><ul><li><strong>小さいタイルから合体する。</strong> 2や4を8や16にすると、角を動かさずに空きが戻ります。</li><li><strong>すべての合体を追わない。</strong> 順番を壊す合体は、8を一回置いておくより損です。</li><li><strong>作業用の一列を残す。</strong> 蛇の反対側は整理中の列です。バラバラの数字で固めないようにします。</li></ul><p>1024は妙手より、256の下に4が出ても慌てないことです。下と右（または下と左）で形を保つ手を探し、そのターンは合体ゼロでも構いません。</p>"),
            sec("1024から2048へ", "<p>1024が角の近くに固定されたら、もう一つの1024を隣に作り、角へ合体させます。</p><p>相方の1024は蛇の上に作り、中央に浮かせません。典型は辺上の512+512です。空きが1マスだけなら、次の出現で終了し得ます。最後の合体の前に、小さいタイルを整理して息をつきます。</p><p>2048のあともルールは同じです。数字が大きいぶん、角を崩したときの回復が長くなります。続きは<a href=\"" + guide("ja", "how-to-reach-4096-8192") + "\">4096と8192の英語ガイド</a>も参照できます。</p>"),
            sec("早く終わるミス", "<ul><li><strong>四方向を均等に使う。</strong> 動いている感じは出ますが、形は壊れます。</li><li><strong>最大タイルを一度だけ角から出す。</strong> 戻らないことが多いです。</li><li><strong>中央へ合体させる。</strong> 大きなタイルの行き先がなくなります。</li><li><strong>形よりスコアを追う。</strong> 辺を壊す+64は損です。</li><li><strong>悪い出現の直後に連打する。</strong> 合体しない落ち着いた一手が、三つの焦りに勝ります。</li></ul>"),
            sec("乱数では埋まらないこと", f"<p>出現位置はランダムです。角の反対側の最後の空きに2が出て負けることはあります。戦略は確率を上げ、必勝にはしません。512や1024で終わった局は形が正しいことが多いので、やり方を毎回変えず同じ規律で再挑戦します。</p><p>待たずに学びたいときは<a href=\"{game('ja','2048-remastered')}\">2048 Remastered</a>のアンドゥを使い、本番はアンドゥのないクラシックに戻します。</p>"),
            sec("変種は別の手順", f"<p>角戦略は標準の4×4と、カップケーキや猫などの見た目替えに使えます。六角、爆弾、Flappy 2048のような複合では崩れます。クラシックを超えたら<a href=\"{guide('ja','10-2048-variants-2026')}\">2026年の2048変種ガイド</a>へ進んでください。</p>"),
        ],
        "es": [
            sec("Qué estás intentando hacer", f"<p>El 2048 clásico es una cuadrícula 4×4. Cada deslizamiento mueve las fichas hasta el borde; los valores iguales adyacentes se fusionan una vez. Después aparece un 2 (cerca del 90 %) o un 4 en una casilla vacía. Pierdes cuando no queda ningún movimiento.</p><p>La pantalla de victoria llega en 2048, y puedes seguir hacia 4096 y 8192. La misma base sirve para ambos: primero 2048. Practica en <a href=\"{game('es','classic-2048')}\">2048 clásico</a>.</p>"),
            sec("La estrategia de la esquina", "<p>Elige una esquina y deja ahí la ficha más alta durante toda la partida. Lo habitual es abajo a la derecha o abajo a la izquierda. Cada cadena de fusiones alimenta esa esquina.</p><ul><li><strong>Abajo + Derecha</strong> — ancla inferior derecha</li><li><strong>Abajo + Izquierda</strong> — ancla inferior izquierda</li></ul><p>La dirección que aleja la ficha (Arriba si anclas abajo a la derecha) es rara y deliberada. Un Arriba impaciente saca el 512 y tira una partida de varios minutos.</p>"),
            sec("Construye una serpiente monótona", "<p>En el borde junto a la esquina, los valores bajan en escalera: 2048 en la esquina, luego 1024, 512, 256, y valores menores hacia dentro. Es la serpiente o cadena monótona.</p><p>Si los valores crecen en un solo eje, cada fusión tiene sitio. Una ficha grande suelta en el centro obliga a partir el orden y tapa fusiones futuras.</p><p>Antes de deslizar, mira si el movimiento conserva la serpiente. Si fusiona ahora pero desordena el borde, suele ser el movimiento incorrecto.</p>"),
            sec("Medio juego: el espacio es el recurso", "<p>Al principio hay huecos de sobra. La mayoría pierde con 256–1024 en el tablero: un mal spawn exige tres jugadas de arreglo.</p><ul><li><strong>Fusiona primero lo pequeño.</strong> Unir 2 y 4 abre casillas sin mover el ancla.</li><li><strong>No persigas cada fusión.</strong> Romper el orden cuesta más que dejar dos 8 sin unir un turno.</li><li><strong>Deja una fila flexible.</strong> La fila opuesta a la serpiente es de trabajo. No la congeles con valores que no encajan.</li></ul><p>Llegar a 1024 es no entrar en pánico cuando un 4 cae bajo tu 256. Busca un Abajo/Derecha (o Abajo/Izquierda) que mantenga la forma, aunque ese turno no fusione nada.</p>"),
            sec("El empujón de 1024 a 2048", "<p>Con un 1024 fijado en la esquina, necesitas otro 1024 al lado y sitio para fusionarlos hacia el ancla.</p><p>Construye la pareja en la serpiente, no en el centro. El camino típico es 512+512 en el borde. Si solo queda un hueco, el siguiente spawn puede cerrar la partida: abre espacio antes de la fusión final.</p><p>Después de 2048 las reglas no cambian. Los números son mayores y el error duele más.</p>"),
            sec("Errores que cortan la partida", "<ul><li><strong>Usar las cuatro direcciones por igual.</strong> Parece actividad y destruye la estructura.</li><li><strong>Sacar la ficha máxima «solo esta vez».</strong> Casi nunca vuelve.</li><li><strong>Fusionar hacia el centro.</strong> Las fichas grandes se quedan sin salida.</li><li><strong>Priorizar la puntuación.</strong> Un +64 que rompe el borde es una pérdida.</li><li><strong>Encadenar deslizamientos tras un mal spawn.</strong> Un turno tranquilo sin fusión vale más que tres en pánico.</li></ul>"),
            sec("Lo que el azar no arregla", f"<p>Un 2 en la última casilla, lejos de la esquina, puede terminar una buena forma. La estrategia mejora las probabilidades. Si mueres en 512 o 1024 con la esquina intacta, repite la misma disciplina en lugar de cambiar de sistema cada partida.</p><p>Para estudiar sin reiniciar, usa el deshacer de <a href=\"{game('es','2048-remastered')}\">2048 Remastered</a>. La versión pura, sin deshacer, es el clásico.</p>"),
            sec("Las variantes piden otro plan", f"<p>La esquina vale para el 4×4 y para la mayoría de temas (cupcakes, gatos). No vale en hexágonos, bombas o Flappy 2048. Si ya ganas al clásico, sigue con la <a href=\"{guide('es','10-2048-variants-2026')}\">guía de variantes</a>.</p>"),
        ],
        "fr": [
            sec("Ce que vous essayez vraiment de faire", f"<p>Le 2048 classique est une grille 4×4. Chaque glissement pousse les tuiles au bord ; deux valeurs égales adjacentes fusionnent une fois. Ensuite un 2 (environ 90 %) ou un 4 apparaît. Vous perdez quand aucun coup ne reste.</p><p>L’écran de victoire arrive à 2048, puis la partie continue vers 4096 et 8192. Même base : atteindre 2048 d’abord. Entraînez-vous sur <a href=\"{game('fr','classic-2048')}\">2048 classique</a>.</p>"),
            sec("La stratégie du coin", "<p>Choisissez un coin et gardez-y la plus grosse tuile pendant toute la partie. Le plus souvent en bas à droite ou en bas à gauche. Chaque fusion nourrit ce coin.</p><ul><li><strong>Bas + Droite</strong> — ancrage bas droite</li><li><strong>Bas + Gauche</strong> — ancrage bas gauche</li></ul><p>La direction qui éloigne l’ancre (Haut si vous ancrez en bas à droite) doit rester rare. Un Haut impatient sort le 512 et casse une partie déjà longue.</p>"),
            sec("Construire un serpent monotone", "<p>Le long du bord, les valeurs descendent en escalier : 2048 dans le coin, puis 1024, 512, 256, et des valeurs plus petites vers l’intérieur.</p><p>Quand l’ordre est monotone, chaque fusion a une place. Une grosse tuile au centre force des séparations et bloque la suite.</p><p>Avant chaque glissement, vérifiez si le coup garde le serpent. Une fusion immédiate qui disperse le bord est en général le mauvais coup.</p>"),
            sec("Milieu de partie : l’espace est la ressource", "<p>Le début pardonne. La plupart des défaites arrivent entre 256 et 1024, quand un mauvais spawn demande trois coups de réparation.</p><ul><li><strong>Fusionnez d’abord les petites tuiles.</strong> Les 2 et les 4 libèrent des cases sans bouger l’ancre.</li><li><strong>Ne courez pas après chaque fusion.</strong> Casser l’ordre coûte plus cher que de laisser deux 8 un tour de plus.</li><li><strong>Gardez une rangée souple.</strong> La rangée opposée au serpent sert à organiser. Ne la figez pas avec des valeurs incompatibles.</li></ul><p>Atteindre 1024, c’est ne pas paniquer quand un 4 tombe sous votre 256. Cherchez un Bas/Droite (ou Bas/Gauche) qui garde la forme, même sans fusion ce tour-là.</p>"),
            sec("Le passage 1024 → 2048", "<p>Avec un 1024 fixé près du coin, il faut un second 1024 adjacent, avec la place de fusionner vers l’ancre.</p><p>Construisez le partenaire sur le serpent, pas au centre. Le schéma typique est 512+512 sur le bord. S’il ne reste qu’une case vide, le prochain spawn peut terminer la partie : créez de l’air avant la fusion finale.</p><p>Après 2048, mêmes règles. Les nombres sont plus grands et l’erreur se répare plus lentement.</p>"),
            sec("Erreurs qui terminent la partie trop tôt", "<ul><li><strong>Utiliser les quatre directions autant.</strong> Cela donne une impression d’action et détruit la structure.</li><li><strong>Sortir la tuile max « juste cette fois ».</strong> Elle revient rarement.</li><li><strong>Fusionner vers le centre.</strong> Les grosses tuiles n’ont plus de destination.</li><li><strong>Chasser le score.</strong> Un +64 qui casse le bord est une perte.</li><li><strong>Enchaîner après un mauvais spawn.</strong> Un tour calme sans fusion bat trois glissements de panique.</li></ul>"),
            sec("Ce que le hasard ne corrige pas", f"<p>Un 2 dans la dernière case, à l’opposé du coin, peut perdre une belle construction. La stratégie améliore les chances. Une fin à 512 ou 1024 avec une forme saine se rejoue avec la même discipline, sans changer de système à chaque partie.</p><p>Pour comprendre un coup sans tout recommencer, utilisez l’annulation de <a href=\"{game('fr','2048-remastered')}\">2048 Remastered</a>. Le classique n’a pas d’annulation.</p>"),
            sec("Les variantes demandent un autre plan", f"<p>Le coin vaut pour le 4×4 et pour la plupart des thèmes (cupcakes, chats). Il ne vaut pas sur l’hexagone, les bombes ou Flappy 2048. Ensuite, lisez le <a href=\"{guide('fr','10-2048-variants-2026')}\">guide des variantes</a>.</p>"),
        ],
        "it": [
            sec("Che cosa stai cercando di fare", f"<p>Il 2048 classico è una griglia 4×4. Ogni swipe sposta le tessere fino al bordo; i valori uguali adiacenti si fondono una volta. Poi compare un 2 (circa il 90 %) o un 4. Perdi quando non restano mosse.</p><p>La vittoria arriva a 2048 e la partita può continuare verso 4096 e 8192. La base è la stessa. Allenati su <a href=\"{game('it','classic-2048')}\">2048 classico</a>.</p>"),
            sec("La strategia dell’angolo", "<p>Scegli un angolo e tienici la tessera più alta per tutta la partita. Di solito in basso a destra o in basso a sinistra. Ogni fusione deve alimentare quell’angolo.</p><ul><li><strong>Basso + Destra</strong> — ancora in basso a destra</li><li><strong>Basso + Sinistra</strong> — ancora in basso a sinistra</li></ul><p>La direzione che allontana l’ancora (Su, se ancori in basso a destra) è rara. Un Su impaziente sposta il 512 e rompe una partita già lunga.</p>"),
            sec("Costruisci un serpente monotono", "<p>Sul bordo accanto all’angolo i valori scendono a scala: 2048 nell’angolo, poi 1024, 512, 256, e valori più piccoli verso l’interno.</p><p>Se l’ordine è monotono, ogni fusione ha una casa. Una tessera grande al centro costringe a spezzare la riga e blocca le mosse successive.</p><p>Prima di ogni swipe controlla se la mossa conserva il serpente. Una fusione immediata che disperde il bordo è di solito la mossa sbagliata.</p>"),
            sec("Metà partita: lo spazio è la risorsa", "<p>L’inizio perdona. Si perde soprattutto tra 256 e 1024, quando un numero nuovo nel posto sbagliato chiede tre mosse di recupero.</p><ul><li><strong>Fondi prima le tessere piccole.</strong> Unire 2 e 4 apre caselle senza spostare l’ancora.</li><li><strong>Non inseguire ogni fusione.</strong> Rompere l’ordine costa più che lasciare due 8 per un turno.</li><li><strong>Tieni una riga flessibile.</strong> La riga opposta al serpente è di lavoro. Non bloccarla con valori che non combaciano.</li></ul><p>Arrivare a 1024 significa non farsi prendere dal panico se un 4 nasce sotto il 256. Cerca un Basso/Destra (o Basso/Sinistra) che mantiene la forma, anche senza fusioni in quel turno.</p>"),
            sec("La spinta da 1024 a 2048", "<p>Con un 1024 fissato vicino all’angolo serve un secondo 1024 adiacente, con spazio per fonderli verso l’ancora.</p><p>Costruisci il partner sul serpente, non al centro. Il percorso tipico è 512+512 sul bordo. Se resta un solo buco, il prossimo spawn può chiudere la partita: fai spazio prima della fusione finale.</p><p>Dopo il 2048 le regole non cambiano. I numeri sono più alti e l’errore si recupera più lentamente.</p>"),
            sec("Errori che chiudono la partita presto", "<ul><li><strong>Usare le quattro direzioni allo stesso modo.</strong> Sembra attività e distrugge la struttura.</li><li><strong>Spostare la tessera massima «solo una volta».</strong> Raramente torna al suo posto.</li><li><strong>Fondere verso il centro.</strong> Le tessere grandi non hanno più una destinazione.</li><li><strong>Inseguire il punteggio.</strong> Un +64 che rompe il bordo è una perdita.</li><li><strong>Continuare dopo un brutto spawn.</strong> Un turno calmo senza fusioni batte tre swipe di panico.</li></ul>"),
            sec("Quello che il caso non sistema", f"<p>Un 2 nell’ultima casella, lontano dall’angolo, può chiudere una buona forma. La strategia alza le probabilità. Una fine a 512 o 1024 con l’angolo integro si rigioca con la stessa disciplina, senza cambiare metodo ogni partita.</p><p>Per rivedere una mossa senza ricominciare, usa l’annulla di <a href=\"{game('it','2048-remastered')}\">2048 Remastered</a>. Il classico non ha annulla.</p>"),
            sec("Le varianti chiedono un altro schema", f"<p>L’angolo vale per il 4×4 e per la maggior parte dei temi (cupcake, gatti). Non vale su esagoni, bombe o Flappy 2048. Poi leggi la <a href=\"{guide('it','10-2048-variants-2026')}\">guida alle varianti</a>.</p>"),
        ],
    }
    for loc, meta in packs.items():
        foot = {
            "ja": ("クラシック2048", "変種ガイド"),
            "es": ("2048 clásico", "Variantes"),
            "fr": ("2048 classique", "Variantes"),
            "it": ("2048 classico", "Varianti"),
        }[loc]
        html_body = "".join(bodies[loc])
        html_body += (
            f'<footer class="article-footer"><p><a href="{game(loc, "classic-2048")}">{foot[0]}</a>'
            f' · <a href="{guide(loc, "10-2048-variants-2026")}">{foot[1]}</a></p></footer>'
        )
        text = page(loc, "how-to-beat-2048", meta["title"], meta["desc"], meta["h1"], meta["deck"], meta["read"], html_body, meta["faq"], meta["crumb"])
        path = ROOT / loc / "guides" / "how-to-beat-2048" / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print("wrote", path)


def write_variants() -> None:
    # Shared factual cards, localized chrome. Each language has full 10 cards.
    labels = {
        "ja": {
            "title": "2026年の2048変種10選：ルール、盤面、見た目替え",
            "desc": "見た目を替えただけでは変種ではありません。仕組み、盤面、テーマのどれが変わるのかで、遊ぶ価値のある10作を分けます。",
            "h1": "2026年の2048変種10選",
            "deck": "2048の名を借りたゲームの多くは、数字を猫やカップケーキに替えただけで、2014年のルールそのものです。それはリスキンであり、変種ではありません。時間を使う価値があるのは、勝ち条件、盤の形、またはプレイのリズムが変わる作品です。",
            "read": "8分",
            "crumb": "2048 Hub",
            "intro_h": "オリジナル、リスキン、変種",
            "intro": [
                "クラシック2048は、四方向に動かす、同じタイルを合体する、新しいタイルが出る、埋まれば負け、という循環です。これは変種ではなく、ほかを測る基準です。",
                "分岐は三つに分かれます。",
            ],
            "buckets": [
                "<strong>仕組みの変種</strong> — 合体は近いが、時間、体力、アンドゥ、ステージ目標が優先順位を変える。",
                "<strong>盤面の変種</strong> — マスの形や方向が変わり、同じ合体でも別のパズルになる。",
                "<strong>テーマのリスキン</strong> — ルールは同じ。魅力は絵と気分。革新ではないが、出来が良ければ一局の価値がある。",
            ],
            "intro_end": "最初の五作を先に置き、残りは2048 Hubの中で差がはっきりするものです。仕組みと盤面は手順まで書き、リスキンはルールの再説明を省きます。",
            "pick_h": "順位ではなく目的で選ぶ",
            "picks": [
                "<strong>リストの前半</strong> — Flower Field（フィードバック）、Out of Control Ark（時間制限）、Cats / BYD / Minecraft（テーマ）",
                "<strong>新しい戦略</strong> — Out of Control Ark、または Hex 2048",
                "<strong>手のリズムが変わる</strong> — Flappy 2048",
                "<strong>アンドゥで練習</strong> — 2048 Remastered",
                "<strong>定番のリスキン</strong> — Cupcakes（広く）、Taylor Swift（ファン向け）",
            ],
            "pick_end": "原作を遊んだことがなければ、先にクラシック2048を遊び、そのあとこのページに戻ってください。何が変わったのかは、基準がないと比較できません。",
            "faq": [
                ("リスキンを遊ぶ意味はありますか？", "見た目や文化的な入口が欲しいならあります。仕組みの新しさを求めるなら、純粋なリスキンはクラシック以上のことを教えません。この10作のうち、Flower Field と Out of Control Ark は体験が変わります。"),
                ("変種はすべて同じルールですか？", "リスキンは同じです。Hexは盤と出現数が変わり、Arkは爆弾と船体、Flappyは飛行、Flower Fieldは到達時の記録、Remasteredはアンドゥが加わります。"),
                ("スマホで遊べますか？", "すべてブラウザで、ダウンロードはありません。HexとFlappyは小さい画面だと精度が要ります。ほかはクラシックに近い感触です。"),
            ],
            "kind": ["仕組み · 進行", "テーマ · 物語", "テーマ · 車種", "テーマ · 既知のIP", "仕組み", "盤面", "仕組み · 複合", "仕組み · アンドゥ", "テーマ · 基準", "テーマ · ファンダム"],
            "for_skip": "向いている人",
        },
    }
    # Build es/fr/it from parallel string tables to keep one card renderer.
    # Cards: list of (slug, icon, name, tag, paras, detail) per locale, plus labels already for ja.
    # To avoid an unmaintainable matrix, write card copy inline per locale below.
    copies = _variant_copies()
    for loc, pack in copies.items():
        bits = [sec(pack["intro_h"], "".join(f"<p>{p}</p>" for p in pack["intro"]) + "<ul>" + "".join(f"<li>{b}</li>" for b in pack["buckets"]) + "</ul><p>" + pack["intro_end"] + "</p>")]
        for i, c in enumerate(pack["cards"], start=1):
            bits.append(card(c["label"], f"{i:02d}", c["icon"], c["name"], game(loc, c["slug"]), c["tag"], c["paras"], c["detail"]))
        bits.append(sec(pack["pick_h"], "<ul>" + "".join(f"<li>{p}</li>" for p in pack["picks"]) + "</ul><p>" + pack["pick_end"] + "</p>"))
        ol = "".join(f'<li><a href="{game(loc, c["slug"])}">{html.escape(c["name"])}</a></li>' for c in pack["cards"])
        bits.append(f'<section class="link-index"><h2>{html.escape(pack["play_h"])}</h2><ol>{ol}</ol></section>')
        bits.append(f'<footer class="article-footer"><p><a href="{guide(loc, "how-to-beat-2048")}">{html.escape(pack["back_howto"])}</a></p></footer>')
        text = page(loc, "10-2048-variants-2026", pack["title"], pack["desc"], pack["h1"], pack["deck"], pack["read"], "".join(bits), pack["faq"], pack["crumb"])
        path = ROOT / loc / "guides" / "10-2048-variants-2026" / "index.html"
        path.write_text(text, encoding="utf-8")
        print("wrote", path, "cards", len(pack["cards"]))


def _variant_copies() -> dict:
    """Full 10-card copy for ja, es, fr, it."""
    return {
        "ja": _ja_variants(),
        "es": _es_variants(),
        "fr": _fr_variants(),
        "it": _it_variants(),
    }


def _cards(loc_rows: list[dict]) -> list[dict]:
    return loc_rows


def _ja_variants() -> dict:
    g = "ja"
    return {
        "title": "2026年の2048変種10選：ルール、盤面、見た目替え",
        "desc": "見た目を替えただけでは変種ではありません。仕組み、盤面、テーマのどれが変わるのかで、遊ぶ価値のある10作を分けます。",
        "h1": "2026年の2048変種10選",
        "deck": "2048の名を借りたゲームの多くは、数字を猫やカップケーキに替えただけで、2014年のルールそのものです。それはリスキンであり、変種ではありません。時間を使う価値があるのは、勝ち条件、盤の形、またはプレイのリズムが変わる作品です。",
        "read": "8分",
        "crumb": "2048 Hub",
        "intro_h": "オリジナル、リスキン、変種",
        "intro": ["クラシック2048は、四方向に動かす、同じタイルを合体する、新しいタイルが出る、埋まれば負け、という循環です。これは変種ではなく、ほかを測る基準です。", "分岐は三つに分かれます。"],
        "buckets": [
            "<strong>仕組みの変種</strong> — 合体は近いが、時間、体力、アンドゥ、ステージ目標が優先順位を変える。",
            "<strong>盤面の変種</strong> — マスの形や方向が変わり、同じ合体でも別のパズルになる。",
            "<strong>テーマのリスキン</strong> — ルールは同じ。魅力は絵と気分。革新ではないが、出来が良ければ一局の価値がある。",
        ],
        "intro_end": "最初の五作を先に置き、残りは2048 Hubの中で差がはっきりするものです。仕組みと盤面は手順まで書き、リスキンはルールの再説明を省きます。",
        "pick_h": "順位ではなく目的で選ぶ",
        "picks": [
            "<strong>リストの前半</strong> — Flower Field（フィードバック）、Out of Control Ark（時間制限）、Cats / BYD / Minecraft（テーマ）",
            "<strong>新しい戦略</strong> — Out of Control Ark、または Hex 2048",
            "<strong>手のリズムが変わる</strong> — Flappy 2048",
            "<strong>アンドゥで練習</strong> — 2048 Remastered",
            "<strong>定番のリスキン</strong> — Cupcakes（広く）、Taylor Swift（ファン向け）",
        ],
        "pick_end": f"原作を遊んだことがなければ、先に<a href=\"{game(g,'classic-2048')}\">クラシック2048</a>を遊び、そのあとこのページに戻ってください。何が変わったのかは、基準がないと比較できません。",
        "play_h": "2048 Hubで遊ぶ",
        "back_howto": "2048の勝ち方",
        "faq": [
            ("リスキンを遊ぶ意味はありますか？", "見た目や文化的な入口が欲しいならあります。仕組みの新しさを求めるなら、純粋なリスキンはクラシック以上のことを教えません。Flower Field と Out of Control Ark は体験が変わり、Cats、BYD、Minecraft は出来の良いリスキンです。"),
            ("変種はすべて同じルールですか？", "リスキンは同じです。Hexは盤と出現数が変わり、Arkは爆弾と船体、Flappyは飛行、Flower Fieldは到達時の記録、Remasteredはアンドゥが加わります。"),
            ("スマホで遊べますか？", "すべてブラウザで、ダウンロードはありません。HexとFlappyは小さい画面だと精度が要ります。ほかはクラシックに近い感触です。"),
        ],
        "cards": [
            {"slug": "flower-field", "icon": "🌼", "name": "2048 Flower Field", "label": "仕組み · 進行と記録", "tag": "合体は同じで、続ける理由が違う", "paras": ["スワイプ、合体、2と4の出現は原作と同じです。タイルは種から開花までの絵です。違うのは、32の初開花から2048の願いの花まで、段階に初めて到達したときだけ短い花の記録が残り、同じ段階の繰り返しでは止まらないことです。", "背景は進行で変わり、収集が残ります。スコア競争ではなく、成長の記録として2048を遊び直す作品です。ArkやHexほど仕組みは深くありません。"], "detail": "<strong>向く人：</strong>数字より進行と雰囲気。<strong>向かない人：</strong>中断のない対戦リズムが欲しい人。"},
            {"slug": "2048-cats", "icon": "🐱", "name": "2048 Cats", "label": "テーマ · 成長の物語", "tag": "数字の代わりに猫の階級が並ぶ", "paras": ["路地の子猫からロイヤルキャットまで、合体の段がキャラクターになります。仕組みは新しくありません。次の目標が「512」ではなく一匹の猫になるだけです。", "慣れた人の戦略は増えません。数字に飽きた人には、収集として続きやすいリスキンです。"], "detail": "<strong>向く人：</strong>絵と具体的な次の段が欲しい人。<strong>向かない人：</strong>ルールの変化だけを探す人。"},
            {"slug": "byd-cars", "icon": "🚗", "name": "2048 BYD Cars", "label": "テーマ · 車種の列", "tag": "シーガルから仰望までの製品列が合体になる", "paras": ["ルールはクラシックです。タイルはBYDの車種で、Seagull、Dolphin、Yuan、Song、Han、TangからYangwangへ上がります。数字より、ラインアップを上ることが目的に見えます。", "MinecraftやTaylor Swiftと同じ種類です。車やEVに関心がなければ、標準的なリスキンです。"], "detail": "<strong>向く人：</strong>車とBYDに関心がある人。<strong>向かない人：</strong>ブランドより新しいルールが欲しい人。"},
            {"slug": "2048-minecraft", "icon": "🟩", "name": "2048 Minecraft", "label": "テーマ · 既知の世界", "tag": "数字の代わりにブロックが並ぶ", "paras": ["土、石、鉱石と、Minecraftの素材を上がっていきます。そのゲームを知っていれば、上位の資源という説明なしで段が分かります。", "知らない人には、カップケーキや猫より入口が狭いブロックのリスキンです。"], "detail": "<strong>向く人：</strong>Minecraftのプレイヤー、合体を子に見せたい人。<strong>向かない人：</strong>その世界に関心がない人。"},
            {"slug": "out-of-control-ark", "icon": "🚢", "name": "Out of Control Ark", "label": "仕組み", "tag": "合体は生き残るための手段になる", "paras": ["4×4のスライドと合体は残ります。高いタイルが時限の爆弾になり、ゼロになると船体が傷みます。角を守る完璧な手を捨てて、タイマーを止める判断が入ります。", "章と星があり、勝ちは2048到達だけではありません。カウントは実時間で進むので、クラシックで悩めた手がここでは即断になります。"], "detail": "<strong>向く人：</strong>基本戦略のあとで緊張と目標が欲しい人。<strong>向かない人：</strong>静かな一局が欲しい人。"},
            {"slug": "hex-2048", "icon": "⬡", "name": "Hex 2048", "label": "盤面", "tag": "六角は角戦略を無効にする", "paras": ["クラシックの高得点は、最大タイルを角に置き、一辺から供給する形に依存します。Hexは六方向で、角がありません。錨は効かず、盤は広がり、ミスが見えやすくなります。", "有効な手ごとに新しいタイルが二つ出ます。クラシックでは一つです。埋まるのが速いです。クラシックで1024や2048が安定している人ほど、配置を一から学び直す盤面です。"], "detail": "<strong>向く人：</strong>クラシックが型にはまった上級者。<strong>向かない人：</strong>失敗の痛手が小さいリラックスが欲しい人。"},
            {"slug": "flappy-2048", "icon": "🐦", "name": "Flappy 2048", "label": "仕組み · ジャンル複合", "tag": "パイプに当たるか、盤が埋まるか", "paras": ["2048の画面に鳥の壁紙を貼った作品ではありません。上下の回避と合体が同じ操作を分け合います。高さと小さな盤の空きを同時に見ます。", "どちらも失敗がはっきりしたゲームです。重ねると、暇なターンがほぼありません。絵ではなくテンポが変わるので、この一覧に入っています。"], "detail": "<strong>向く人：</strong>アーケードの速度と同時処理。<strong>向かない人：</strong>ゆっくり最適化したい人。"},
            {"slug": "2048-remastered", "icon": "🎮", "name": "2048 Remastered", "label": "仕組み · アンドゥ", "tag": "ルールはクラシックで、アンドゥが判断を変える", "paras": ["見た目は磨かれた標準2048です。違いは限られたアンドゥです。原作は一手が戻せません。その不可逆さがリスクを作っています。アンドゥは試行を広げ、その緊張を外します。", "盤の形が変わらなくても、感触は変わります。原作がなぜ厳いかを一度確かめる価値があります。"], "detail": "<strong>向く人：</strong>配置を学び、ミスから戻りたい人。<strong>向かない人：</strong>不可逆であること自体が魅力の人。"},
            {"slug": "2048-cupcakes", "icon": "🧁", "name": "2048 Cupcakes", "label": "テーマ · 基準になるリスキン", "tag": "数字がカップケーキの段になる", "paras": ["ルールはクラシックです。数字がカップケーキの段階に替わります。色の段が読みやすく、桁を読まなくても進行が分かります。似たクローンより残った理由はそこです。", "角戦略はそのまま使えます。新しいパズルではありません。負荷が低く、絵が明確な入門用です。"], "detail": "<strong>向く人：</strong>初めての人、ゲームに慣れていない相手。<strong>向かない人：</strong>ルールの変化が欲しい人。ArkかHexへ。"},
            {"slug": "taylor-swift-2048", "icon": "🎤", "name": "Taylor Swift 2048", "label": "テーマ · ファンダム", "tag": "高得点より、次の段が何か", "paras": ["タイルは時代やアルバムに沿った絵です。ファンには各段が記号で、上達より「次は何か」で手が伸びます。ファンでなければ、追加の引力はないリスキンです。", "仕組みの革新はゼロで、遊ぶ理由が非常に具体的です。対象かどうかで評価が決まります。"], "detail": "<strong>向く人：</strong>Taylor Swiftのリスナー。<strong>向かない人：</strong>テーマに関心がない人。"},
        ],
    }


def _es_variants() -> dict:
    g = "es"
    return {
        "title": "10 variantes de 2048 en 2026: reglas, tablero y temas",
        "desc": "Cambiar el dibujo no crea una variante. Esta guía separa 10 juegos según si cambian las reglas, el tablero o solo el tema.",
        "h1": "10 variantes de 2048 en 2026",
        "deck": "Muchos juegos usan el nombre 2048 y solo cambian los números por gatos o cupcakes. Las reglas siguen siendo las de 2014. Eso es un tema, no una variante. Merecen tiempo los que cambian la condición de victoria, la forma del tablero o el ritmo.",
        "read": "8 min",
        "crumb": "2048 Hub",
        "intro_h": "Original, tema o variante",
        "intro": ["El 2048 clásico es un ciclo: deslizar en cuatro direcciones, fusionar iguales, aparecer una ficha, perder si el tablero se llena. No es una variante: es la base.", "A partir de ahí hay tres grupos."],
        "buckets": [
            "<strong>Variantes de reglas</strong>: la fusión sigue siendo familiar, pero el tiempo, la vida, el deshacer o los objetivos cambian la prioridad.",
            "<strong>Variantes de tablero</strong>: cambia la forma o las direcciones, y la misma suma produce otro puzle.",
            "<strong>Temas</strong>: las reglas coinciden con el original. El atractivo es visual. No innovan, pero algunos están lo bastante cuidados para una partida.",
        ],
        "intro_end": "Las cinco primeras van delante. El resto son las que más se distinguen en 2048 Hub. En reglas y tablero hay más detalle; en los temas no se repiten las reglas.",
        "pick_h": "Elige por objetivo, no por puesto",
        "picks": [
            "<strong>Las cinco primeras</strong> — Flower Field (avisos), Out of Control Ark (presión), Cats / BYD / Minecraft (tema)",
            "<strong>Estrategia nueva</strong> — Out of Control Ark o Hex 2048",
            "<strong>Otro ritmo en las manos</strong> — Flappy 2048",
            "<strong>Practicar con deshacer</strong> — 2048 Remastered",
            "<strong>Tema de referencia</strong> — Cupcakes (general) y Taylor Swift (fans)",
        ],
        "pick_end": f"Si nunca jugaste al original, empieza por <a href=\"{game(g,'classic-2048')}\">2048 clásico</a> y vuelve. Sin esa base es difícil ver qué cambió cada versión.",
        "play_h": "Jugar en 2048 Hub",
        "back_howto": "Cómo ganar en 2048",
        "faq": [
            ("¿Merece la pena un simple cambio de tema?", "Sí, si buscas un gancho visual. No, si buscas reglas nuevas: un tema puro no enseña nada que el clásico no enseñe. Flower Field y Out of Control Ark sí cambian la experiencia. Cats, BYD y Minecraft siguen siendo temas, bien hechos."),
            ("¿Todas usan las mismas reglas?", "Los temas, sí. Hex cambia la rejilla y cuántas fichas aparecen. Ark añade bombas y casco. Flappy añade el vuelo. Flower Field añade mensajes al llegar a un nivel. Remastered añade deshacer."),
            ("¿Funcionan en el móvil?", "Todos van en el navegador, sin descarga. Hex y Flappy piden más precisión en pantalla pequeña. El resto se parece al clásico al tacto."),
        ],
        "cards": [
            {"slug": "flower-field", "icon": "🌼", "name": "2048 Flower Field", "label": "Reglas · progreso", "tag": "La fusión es la misma; el motivo para seguir, no", "paras": ["Deslizar, fusionar y los 2/4 funcionan como en el original. Las fichas muestran una planta que crece. La diferencia es el registro: la primera vez que llegas a ciertos niveles, de la primera flor en 32 a la flor del deseo en 2048, el juego anota un mensaje corto. Repetir el mismo nivel no vuelve a interrumpir.", "El fondo cambia con el avance. Es menos profundo que Ark o Hex, pero convierte el 2048 en un diario de crecimiento y no solo en una puntuación."], "detail": "<strong>Para:</strong> quien juega por el avance y el ambiente. <strong>Sáltalo si:</strong> quieres una partida continua, sin avisos."},
            {"slug": "2048-cats", "icon": "🐱", "name": "2048 Cats", "label": "Tema · relato", "tag": "Los rangos de gatos sustituyen al número abstracto", "paras": ["De gatito callejero a gato real, cada fusión es un personaje más «noble». No hay mecánica nueva. El siguiente objetivo es un gato, no un 512.", "Quien ya domina el clásico no aprende estrategia. Quien se aburre de los números sí tiene un motivo para seguir."], "detail": "<strong>Para:</strong> un objetivo concreto y un dibujo claro. <strong>Sáltalo si:</strong> solo quieres reglas distintas."},
            {"slug": "byd-cars", "icon": "🚗", "name": "2048 BYD Cars", "label": "Tema · gama", "tag": "La cadena de fusión es la gama BYD", "paras": ["Reglas clásicas. Las fichas son modelos BYD, de Seagull y Dolphin hasta Yangwang. Subir se lee como ascender en la gama, no como un entero desnudo.", "Es el mismo tipo de juego que Minecraft o Taylor Swift: cero novedad mecánica, valor ligado al reconocimiento."], "detail": "<strong>Para:</strong> aficionados a los coches y a BYD. <strong>Sáltalo si:</strong> querías reglas nuevas."},
            {"slug": "2048-minecraft", "icon": "🟩", "name": "2048 Minecraft", "label": "Tema · mundo conocido", "tag": "Bloques en lugar de números", "paras": ["Tierra, piedra, menas: la cadena sube por materiales del estilo Minecraft. Si conoces el juego, el nivel se entiende solo.", "Sin ese contexto es un tema de bloques con menos gancho que Cupcakes o Cats."], "detail": "<strong>Para:</strong> jugadores de Minecraft. <strong>Sáltalo si:</strong> ese mundo no te dice nada."},
            {"slug": "out-of-control-ark", "icon": "🚢", "name": "Out of Control Ark", "label": "Reglas", "tag": "Fusionar es la forma de seguir vivo", "paras": ["Sigue siendo un 4×4, pero las fichas altas pueden volverse bombas con cuenta atrás. Si llegan a cero, dañan el casco. A veces conviene sacrificar la esquina perfecta para parar un temporizador.", "Hay capítulos y estrellas: ganar no es solo llegar a 2048. El tiempo corre, así que las jugadas que en el clásico se piensan aquí se deciden ya."], "detail": "<strong>Para:</strong> quien ya conoce la base y quiere tensión. <strong>Sáltalo si:</strong> buscas una partida tranquila."},
            {"slug": "hex-2048", "icon": "⬡", "name": "Hex 2048", "label": "Tablero", "tag": "El hexágono anula la estrategia de la esquina", "paras": ["Las puntuaciones altas del clásico apoyan la ficha mayor en una esquina. Hex tiene seis direcciones y no hay esquina estable. El ancla falla y el tablero se llena de otra manera.", "Cada jugada válida crea dos fichas, no una. Si ya llegas a 1024 o 2048 en el clásico, aquí vuelves a aprender la disposición. Es el cambio de tablero más profundo de la lista."], "detail": "<strong>Para:</strong> quien encuentra el clásico demasiado pautado. <strong>Sáltalo si:</strong> quieres poco castigo por fallar."},
            {"slug": "flappy-2048", "icon": "🐦", "name": "Flappy 2048", "label": "Reglas · híbrido", "tag": "Dos formas de perder: el tubo o el tablero lleno", "paras": ["No es un fondo de pájaro sobre el 2048. Esquivar en vertical y fusionar comparten la atención. Hay que mirar la altura y las casillas libres.", "Casi no hay turnos muertos. Entra en la lista porque cambia el tempo, no solo el dibujo."], "detail": "<strong>Para:</strong> ritmo arcade. <strong>Sáltalo si:</strong> prefieres optimizar despacio."},
            {"slug": "2048-remastered", "icon": "🎮", "name": "2048 Remastered", "label": "Reglas · deshacer", "tag": "Reglas clásicas; deshacer cambia la decisión", "paras": ["Parece un 2048 pulido. La diferencia es un deshacer limitado. El original no permite volver atrás, y eso define el riesgo. Deshacer abre pruebas y quita esa tensión.", "Aunque la rejilla no cambie, la sensación sí. Sirve para ver por qué el original es duro."], "detail": "<strong>Para:</strong> aprender la disposición. <strong>Sáltalo si:</strong> lo irreversible es justo lo que te gusta."},
            {"slug": "2048-cupcakes", "icon": "🧁", "name": "2048 Cupcakes", "label": "Tema · referencia", "tag": "La plantilla del tema, y por qué se entiende antes", "paras": ["Reglas clásicas; los números son niveles de cupcake. El color marca el salto mejor que muchos clones, así que se nota el progreso sin leer cifras.", "La estrategia de la esquina sigue valiendo. No hay puzle nuevo. El valor es una carga menor y un dibujo claro."], "detail": "<strong>Para:</strong> una primera partida. <strong>Sáltalo si:</strong> querías otras reglas. Prueba Ark o Hex."},
            {"slug": "taylor-swift-2048", "icon": "🎤", "name": "Taylor Swift 2048", "label": "Tema · fans", "tag": "El motivo pasa de la puntuación al siguiente nivel", "paras": ["Las fichas siguen eras y álbumes. Para quien sigue a Taylor Swift, cada paso es un símbolo reconocible. Para el resto, es un tema genérico.", "Cero innovación mecánica y una razón de juego muy concreta. La calidad depende de si eres el público."], "detail": "<strong>Para:</strong> fans de Taylor Swift. <strong>Sáltalo si:</strong> el tema no te aporta nada."},
        ],
    }


def _fr_variants() -> dict:
    g = "fr"
    return {
        "title": "10 variantes de 2048 en 2026 : règles, plateau et thèmes",
        "desc": "Changer le dessin ne crée pas une variante. Ce guide classe 10 jeux selon ce qui change vraiment : les règles, le plateau ou seulement le thème.",
        "h1": "10 variantes de 2048 en 2026",
        "deck": "Beaucoup de jeux portent le nom 2048 et remplacent seulement les nombres par des chats ou des cupcakes. Les règles restent celles de 2014. C’est un thème, pas une variante. Ce qui mérite du temps change la condition de victoire, la forme du plateau ou le rythme.",
        "read": "8 min",
        "crumb": "2048 Hub",
        "intro_h": "Original, thème ou variante",
        "intro": ["Le 2048 classique est une boucle : glisser dans quatre directions, fusionner les égaux, faire apparaître une tuile, perdre si la grille est pleine. Ce n’est pas une variante, c’est la référence.", "Les forks se rangent en trois groupes."],
        "buckets": [
            "<strong>Variantes de règles</strong> — la fusion reste proche, mais le temps, la vie, l’annulation ou les objectifs changent la priorité.",
            "<strong>Variantes de plateau</strong> — la forme ou les directions changent, et la même addition devient un autre puzzle.",
            "<strong>Thèmes</strong> — les règles sont celles de l’original. L’intérêt est visuel. Pas d’innovation, mais certaines sont assez soignées pour une partie.",
        ],
        "intro_end": "Les cinq premiers passent devant. Le reste distingue vraiment le catalogue 2048 Hub. Les règles et le plateau sont détaillés ; les thèmes ne réexpliquent pas les règles.",
        "pick_h": "Choisir selon le but, pas selon le rang",
        "picks": [
            "<strong>Les cinq premiers</strong> — Flower Field (retours), Out of Control Ark (pression), Cats / BYD / Minecraft (thèmes)",
            "<strong>Nouvelle stratégie</strong> — Out of Control Ark ou Hex 2048",
            "<strong>Un autre rythme</strong> — Flappy 2048",
            "<strong>S’entraîner avec annulation</strong> — 2048 Remastered",
            "<strong>Thèmes de référence</strong> — Cupcakes (large public) et Taylor Swift (fans)",
        ],
        "pick_end": f"Si vous n’avez jamais joué à l’original, commencez par <a href=\"{game(g,'classic-2048')}\">2048 classique</a> puis revenez. Sans cette base, il est difficile de voir ce que chaque fork a changé.",
        "play_h": "Jouer sur 2048 Hub",
        "back_howto": "Réussir au 2048",
        "faq": [
            ("Un simple changement de thème vaut-il le coup ?", "Oui si vous voulez un repère visuel. Non si vous cherchez des règles nouvelles : un thème pur n’apprend rien que le classique n’apprenne pas. Flower Field et Out of Control Ark changent l’expérience. Cats, BYD et Minecraft restent des thèmes, bien faits."),
            ("Toutes les variantes ont-elles les mêmes règles ?", "Les thèmes, oui. Hex change la grille et le nombre de tuiles. Ark ajoute des bombes et la coque. Flappy ajoute le vol. Flower Field ajoute un message à certains paliers. Remastered ajoute l’annulation."),
            ("Est-ce que ça marche sur mobile ?", "Tous les jeux tournent dans le navigateur, sans téléchargement. Hex et Flappy demandent plus de précision sur un petit écran. Le reste est proche du classique au doigt."),
        ],
        "cards": [
            {"slug": "flower-field", "icon": "🌼", "name": "2048 Flower Field", "label": "Règles · progression", "tag": "Même fusion, autre raison de continuer", "paras": ["Glisser, fusionner et les 2/4 fonctionnent comme l’original. Les tuiles montrent une plante qui pousse. La différence est le carnet : la première fois que vous atteignez certains paliers, de la première fleur à 32 jusqu’à la fleur du vœu à 2048, le jeu note un court message. Répéter le même palier ne coupe plus la partie.", "Le fond évolue. C’est moins profond qu’Ark ou Hex, mais le 2048 devient un journal de croissance plutôt qu’un score."], "detail": "<strong>Pour :</strong> le progrès et l’ambiance. <strong>Passez si :</strong> vous voulez un flux sans interruption."},
            {"slug": "2048-cats", "icon": "🐱", "name": "2048 Cats", "label": "Thème · récit", "tag": "Des rangs de chats à la place des nombres", "paras": ["Du chaton de ruelle au chat royal, chaque palier est un personnage. Rien de neuf dans les règles. Le prochain but est un chat, pas un 512.", "Un joueur expérimenté n’apprend pas de stratégie. Quelqu’un lassé des chiffres y trouve une collection."], "detail": "<strong>Pour :</strong> un objectif visible. <strong>Passez si :</strong> vous ne voulez que des règles nouvelles."},
            {"slug": "byd-cars", "icon": "🚗", "name": "2048 BYD Cars", "label": "Thème · gamme", "tag": "La chaîne de fusion est la gamme BYD", "paras": ["Règles classiques. Les tuiles montrent des modèles BYD, de Seagull jusqu’à Yangwang. Monter se lit comme gravir la gamme.", "Même famille que Minecraft ou Taylor Swift : aucune nouveauté mécanique, une valeur liée à la reconnaissance."], "detail": "<strong>Pour :</strong> amateurs d’autos et de BYD. <strong>Passez si :</strong> vous vouliez d’autres règles."},
            {"slug": "2048-minecraft", "icon": "🟩", "name": "2048 Minecraft", "label": "Thème · univers connu", "tag": "Des blocs à la place des nombres", "paras": ["Terre, pierre, minerais : la chaîne monte dans des matériaux de type Minecraft. Si vous connaissez le jeu, le palier se comprend seul.", "Sans ce contexte, c’est un thème de blocs moins large que Cupcakes ou Cats."], "detail": "<strong>Pour :</strong> joueurs Minecraft. <strong>Passez si :</strong> cet univers ne vous parle pas."},
            {"slug": "out-of-control-ark", "icon": "🚢", "name": "Out of Control Ark", "label": "Règles", "tag": "Fusionner sert à rester en vie", "paras": ["Le 4×4 reste, mais les grosses tuiles peuvent devenir des bombes à compte à rebours. À zéro, la coque prend des dégâts. Il faut parfois abandonner un coin parfait pour stopper un minuteur.", "Des chapitres et des étoiles font que gagner n’est pas seulement atteindre 2048. Le temps avance : les coups que l’on rumine dans le classique se décident ici tout de suite."], "detail": "<strong>Pour :</strong> la tension après les bases. <strong>Passez si :</strong> vous voulez une partie calme."},
            {"slug": "hex-2048", "icon": "⬡", "name": "Hex 2048", "label": "Plateau", "tag": "L’hexagone annule la stratégie du coin", "paras": ["Les gros scores du classique posent la plus grosse tuile dans un coin. Hex a six directions et plus de coin stable. L’ancre ne tient plus.", "Chaque coup valide fait apparaître deux tuiles, pas une. Le plateau se remplit plus vite. Si vous atteignez souvent 1024 ou 2048 en classique, ici vous réapprenez la disposition. C’est le changement de plateau le plus net de la liste."], "detail": "<strong>Pour :</strong> qui trouve le classique trop cadré. <strong>Passez si :</strong> vous voulez un échec peu coûteux."},
            {"slug": "flappy-2048", "icon": "🐦", "name": "Flappy 2048", "label": "Règles · hybride", "tag": "Deux défaites : le tuyau ou la grille pleine", "paras": ["Ce n’est pas un fond d’oiseau sur l’interface 2048. L’esquive verticale et la fusion partagent l’attention. Il faut surveiller l’altitude et les cases libres.", "Il n’y a presque plus de tour mort. Le jeu est dans la liste parce que le tempo change, pas seulement l’image."], "detail": "<strong>Pour :</strong> le rythme arcade. <strong>Passez si :</strong> vous préférez optimiser lentement."},
            {"slug": "2048-remastered", "icon": "🎮", "name": "2048 Remastered", "label": "Règles · annulation", "tag": "Règles classiques ; l’annulation change la décision", "paras": ["L’aspect est un 2048 soigné. La différence est une annulation limitée. L’original ne revient pas en arrière, et cette irréversibilité fait le risque. Annuler élargit les essais et retire cette tension.", "La grille ne change pas, la sensation oui. Utile pour comprendre pourquoi l’original reste dur."], "detail": "<strong>Pour :</strong> apprendre la disposition. <strong>Passez si :</strong> l’irréversibilité est tout l’intérêt."},
            {"slug": "2048-cupcakes", "icon": "🧁", "name": "2048 Cupcakes", "label": "Thème · référence", "tag": "Le modèle du thème, plus lisible que bien des clones", "paras": ["Règles classiques ; les nombres deviennent des cupcakes. Les paliers de couleur se lisent sans déchiffrer les chiffres, mieux que beaucoup de copies.", "La stratégie du coin fonctionne encore. Pas de nouveau puzzle. L’intérêt est une charge plus faible et un dessin clair."], "detail": "<strong>Pour :</strong> une première partie. <strong>Passez si :</strong> vous vouliez d’autres règles. Essayez Ark ou Hex."},
            {"slug": "taylor-swift-2048", "icon": "🎤", "name": "Taylor Swift 2048", "label": "Thème · fans", "tag": "Le motif passe du score au palier suivant", "paras": ["Les tuiles suivent des ères et des albums. Pour les fans, chaque étape est un symbole. Pour les autres, c’est un thème générique.", "Aucune innovation mécanique, une raison de jouer très précise. La qualité dépend du public."], "detail": "<strong>Pour :</strong> les fans de Taylor Swift. <strong>Passez si :</strong> le thème ne vous apporte rien."},
        ],
    }


def _it_variants() -> dict:
    g = "it"
    return {
        "title": "10 varianti di 2048 nel 2026: regole, tavola e temi",
        "desc": "Cambiare il disegno non crea una variante. Questa guida divide 10 giochi in base a ciò che cambia davvero: regole, tavola o solo tema.",
        "h1": "10 varianti di 2048 nel 2026",
        "deck": "Molti giochi usano il nome 2048 e sostituiscono solo i numeri con gatti o cupcake. Le regole restano quelle del 2014. Quello è un tema, non una variante. Meritano tempo i titoli che cambiano la vittoria, la forma della tavola o il ritmo.",
        "read": "8 min",
        "crumb": "2048 Hub",
        "intro_h": "Originale, tema o variante",
        "intro": ["Il 2048 classico è un ciclo: scorrere in quattro direzioni, unire i valori uguali, far comparire una tessera, perdere se la griglia è piena. Non è una variante: è il riferimento.", "I fork stanno in tre gruppi."],
        "buckets": [
            "<strong>Varianti di regole</strong> — la fusione resta familiare, ma tempo, vita, annulla o obiettivi cambiano la priorità.",
            "<strong>Varianti di tavola</strong> — cambiano forma o direzioni, e la stessa somma diventa un altro puzzle.",
            "<strong>Temi</strong> — le regole sono quelle originali. L’interesse è visivo. Non innovano, ma alcuni sono abbastanza curati per una partita.",
        ],
        "intro_end": "I primi cinque stanno davanti. Il resto sono le differenze nette nel catalogo 2048 Hub. Regole e tavola sono spiegate; i temi non ripetono le regole.",
        "pick_h": "Scegli in base allo scopo, non alla posizione",
        "picks": [
            "<strong>I primi cinque</strong> — Flower Field (feedback), Out of Control Ark (pressione), Cats / BYD / Minecraft (temi)",
            "<strong>Strategia nuova</strong> — Out of Control Ark o Hex 2048",
            "<strong>Un altro ritmo</strong> — Flappy 2048",
            "<strong>Allenarsi con annulla</strong> — 2048 Remastered",
            "<strong>Temi di riferimento</strong> — Cupcakes (ampio) e Taylor Swift (fan)",
        ],
        "pick_end": f"Se non hai mai giocato all’originale, inizia da <a href=\"{game(g,'classic-2048')}\">2048 classico</a> e torna qui. Senza quella base è difficile vedere che cosa è cambiato.",
        "play_h": "Gioca su 2048 Hub",
        "back_howto": "Come vincere a 2048",
        "faq": [
            ("Vale la pena un semplice cambio di tema?", "Sì, se cerchi un aggancio visivo. No, se cerchi regole nuove: un tema puro non insegna nulla che il classico non insegni. Flower Field e Out of Control Ark cambiano l’esperienza. Cats, BYD e Minecraft restano temi, fatti bene."),
            ("Tutte le varianti usano le stesse regole?", "I temi sì. Hex cambia la griglia e quante tessere compaiono. Ark aggiunge bombe e scafo. Flappy aggiunge il volo. Flower Field aggiunge un messaggio a certi livelli. Remastered aggiunge annulla."),
            ("Funzionano sul telefono?", "Tutti i giochi girano nel browser, senza download. Hex e Flappy chiedono più precisione su uno schermo piccolo. Il resto è vicino al classico al tocco."),
        ],
        "cards": [
            {"slug": "flower-field", "icon": "🌼", "name": "2048 Flower Field", "label": "Regole · progressi", "tag": "Stessa fusione, un altro motivo per continuare", "paras": ["Swipe, fusione e i 2/4 funzionano come nell’originale. Le tessere mostrano una pianta che cresce. La differenza è il quaderno: la prima volta che raggiungi certi livelli, dal primo fiore a 32 al fiore del desiderio a 2048, il gioco annota un messaggio breve. Ripetere lo stesso livello non interrompe di nuovo.", "Lo sfondo cambia. È meno profondo di Ark o Hex, ma il 2048 diventa un diario di crescita e non solo un punteggio."], "detail": "<strong>Per:</strong> progressi e atmosfera. <strong>Salta se:</strong> vuoi un flusso senza interruzioni."},
            {"slug": "2048-cats", "icon": "🐱", "name": "2048 Cats", "label": "Tema · racconto", "tag": "I ranghi dei gatti al posto dei numeri", "paras": ["Dal gattino di strada al gatto reale, ogni livello è un personaggio. Nessuna regola nuova. Il prossimo obiettivo è un gatto, non un 512.", "Chi conosce già il classico non impara strategia. Chi è stanco dei numeri ha una collezione."], "detail": "<strong>Per:</strong> un obiettivo visibile. <strong>Salta se:</strong> cerchi solo regole diverse."},
            {"slug": "byd-cars", "icon": "🚗", "name": "2048 BYD Cars", "label": "Tema · gamma", "tag": "La catena di fusione è la gamma BYD", "paras": ["Regole classiche. Le tessere sono modelli BYD, da Seagull fino a Yangwang. Salire si legge come avanzare nella gamma.", "Stessa famiglia di Minecraft o Taylor Swift: zero novità meccanica, valore legato al riconoscimento."], "detail": "<strong>Per:</strong> chi segue le auto e BYD. <strong>Salta se:</strong> volevi altre regole."},
            {"slug": "2048-minecraft", "icon": "🟩", "name": "2048 Minecraft", "label": "Tema · mondo noto", "tag": "Blocchi al posto dei numeri", "paras": ["Terra, pietra, minerali: la catena sale tra materiali in stile Minecraft. Se conosci il gioco, il livello si capisce da solo.", "Senza quel contesto è un tema di blocchi meno ampio di Cupcakes o Cats."], "detail": "<strong>Per:</strong> giocatori di Minecraft. <strong>Salta se:</strong> quel mondo non ti interessa."},
            {"slug": "out-of-control-ark", "icon": "🚢", "name": "Out of Control Ark", "label": "Regole", "tag": "Unire le tessere serve a restare vivi", "paras": ["Resta un 4×4, ma le tessere alte possono diventare bombe con conto alla rovescia. A zero danneggiano lo scafo. A volte conviene sacrificare l’angolo perfetto per fermare un timer.", "Ci sono capitoli e stelle: vincere non è solo arrivare a 2048. Il tempo scorre, quindi le mosse che nel classico si meditano qui si decidono subito."], "detail": "<strong>Per:</strong> tensione dopo le basi. <strong>Salta se:</strong> vuoi una partita calma."},
            {"slug": "hex-2048", "icon": "⬡", "name": "Hex 2048", "label": "Tavola", "tag": "L’esagono annulla la strategia dell’angolo", "paras": ["I punteggi alti del classico tengono la tessera più grande in un angolo. Hex ha sei direzioni e non ha un angolo stabile. L’ancora non regge.", "Ogni mossa valida fa comparire due tessere, non una. La griglia si riempie prima. Se arrivi spesso a 1024 o 2048 nel classico, qui riimpari la disposizione. È il cambio di tavola più netto dell’elenco."], "detail": "<strong>Per:</strong> chi trova il classico troppo schematico. <strong>Salta se:</strong> vuoi un errore poco costoso."},
            {"slug": "flappy-2048", "icon": "🐦", "name": "Flappy 2048", "label": "Regole · ibrido", "tag": "Due sconfitte: il tubo o la griglia piena", "paras": ["Non è uno sfondo di uccello sull’interfaccia 2048. Schivare in verticale e unire le tessere dividono l’attenzione. Vanno guardate quota e caselle libere.", "Non ci sono quasi turni morti. È in elenco perché cambia il tempo di gioco, non solo il disegno."], "detail": "<strong>Per:</strong> ritmo arcade. <strong>Salta se:</strong> preferisci ottimizzare con calma."},
            {"slug": "2048-remastered", "icon": "🎮", "name": "2048 Remastered", "label": "Regole · annulla", "tag": "Regole classiche; annulla cambia la decisione", "paras": ["Sembra un 2048 curato. La differenza è un annulla limitato. L’originale non torna indietro, e quell’irreversibilità fa il rischio. Annullare allarga le prove e toglie quella tensione.", "La griglia non cambia, la sensazione sì. Utile per capire perché l’originale resta duro."], "detail": "<strong>Per:</strong> imparare la disposizione. <strong>Salta se:</strong> l’irreversibilità è il punto."},
            {"slug": "2048-cupcakes", "icon": "🧁", "name": "2048 Cupcakes", "label": "Tema · riferimento", "tag": "Il modello del tema, più leggibile di molti cloni", "paras": ["Regole classiche; i numeri diventano cupcake. I salti di colore si leggono senza decifrare le cifre, meglio di molte copie.", "La strategia dell’angolo funziona ancora. Non c’è un puzzle nuovo. Il valore è un carico più basso e un disegno chiaro."], "detail": "<strong>Per:</strong> una prima partita. <strong>Salta se:</strong> volevi altre regole. Prova Ark o Hex."},
            {"slug": "taylor-swift-2048", "icon": "🎤", "name": "Taylor Swift 2048", "label": "Tema · fan", "tag": "Il motivo passa dal punteggio al livello successivo", "paras": ["Le tessere seguono ere e album. Per i fan ogni passo è un simbolo. Per gli altri è un tema generico.", "Zero innovazione meccanica e un motivo di gioco molto preciso. La qualità dipende dal pubblico."], "detail": "<strong>Per:</strong> fan di Taylor Swift. <strong>Salta se:</strong> il tema non aggiunge nulla."},
        ],
    }


def main() -> None:
    write_howto()
    write_variants()


if __name__ == "__main__":
    main()
