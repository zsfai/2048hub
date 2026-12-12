#!/usr/bin/env python3
"""Long-form guides for pt, de, tr, and ko, plus hreflang on the older copies."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from hub_lang import FOLDER_LOCALES, SITE, html_lang, render_hreflang

ROOT = Path(__file__).resolve().parents[1]
SLUGS = ("how-to-beat-2048", "10-2048-variants-2026")


def guide_urls(slug: str) -> dict[str, str]:
    return {
        "en": f"{SITE}/guides/{slug}/",
        **{loc: f"{SITE}/{loc}/guides/{slug}/" for loc in FOLDER_LOCALES},
    }


def hrefs(slug: str) -> str:
    return render_hreflang(guide_urls(slug), "  ")


def game(loc: str, slug: str) -> str:
    if slug == "out-of-control-ark":
        return f"{SITE}/{slug}/"
    return f"{SITE}/{loc}/{slug}/"


def gurl(loc: str, slug: str) -> str:
    return f"{SITE}/{loc}/guides/{slug}/"


def page(loc: str, slug: str, title: str, desc: str, h1: str, deck: str, body: str, faq: list[tuple[str, str]]) -> str:
    url = gurl(loc, slug)
    lang = html_lang(loc)
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "url": url,
        "inLanguage": lang,
        "author": {"@type": "Organization", "name": "2048 Hub"},
        "publisher": {"@type": "Organization", "name": "2048 Hub", "url": f"{SITE}/"},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
    }
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq
        ],
    }
    faq_html = "".join(
        f'<div class="faq-item"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>' for q, a in faq
    )
    return f"""<!DOCTYPE html>
<html lang="{lang}">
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
<meta property="og:image" content="{SITE}/og-image.png">
<link rel="icon" href="../../../favicon.svg">
<link rel="stylesheet" href="../../../guides/_shared/article.css">
<script type="application/ld+json">
{json.dumps(article_ld, ensure_ascii=False, indent=2)}
</script>
<script type="application/ld+json">
{json.dumps(faq_ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<nav class="site-nav"><a href="{SITE}/{loc}/">← 2048 Hub</a></nav>
<article>
<header class="article-header"><h1>{html.escape(h1)}</h1>
<p class="deck">{html.escape(deck)}</p></header>
{body}
<section class="prose-section"><h2>FAQ</h2>{faq_html}</section>
</article>
</body>
</html>
"""


def sec(h2: str, inner: str) -> str:
    return f'<section class="prose-section"><h2>{html.escape(h2)}</h2>{inner}</section>'


def write_howto() -> None:
    packs = {
        "pt": {
            "title": "Como ganhar no 2048: canto fixo e só duas direções",
            "desc": "Guia prático para a peça 2048: ancorar um canto, jogar em duas direções e evitar os erros que fecham a partida antes de 512.",
            "h1": "Como ganhar no 2048",
            "deck": "Ganhar costuma ser fundir duas peças de 1024. Não é uma peça sortuda: é ordem no tabuleiro. A maioria das partidas morre do mesmo jeito: a peça maior sai do canto, as direções viram sorteio e as peças pequenas entopem o campo.",
            "faq": [
                ("Dá para ganhar sempre?", "Não. A casa nova é aleatória e alguns tabuleiros fecham mesmo com boa técnica. A estratégia sobe a taxa de vitórias, não cada partida."),
                ("Canto inferior esquerdo ou direito?", "Os dois servem. Embaixo e esquerda, ou embaixo e direita. O que importa é não trocar de canto no meio da partida."),
                ("Quanto tempo até a primeira 2048?", "De algumas tentativas a algumas dezenas, até as duas direções saírem sozinhas. Depois a 2048 continua difícil, mas repetível."),
            ],
        },
        "de": {
            "title": "2048 gewinnen: feste Ecke und nur zwei Richtungen",
            "desc": "Konkrete Anleitung zum 2048-Stein: eine Ecke halten, in zwei Richtungen spielen und die Fehler vermeiden, die vor 512 enden.",
            "h1": "2048 gewinnen",
            "deck": "Gewinnen heißt meist, zwei 1024-Steine zu verbinden. Das ist keine Glücksfrage, sondern Ordnung auf dem Feld. Die meisten Runden sterben gleich: der größte Stein verlässt die Ecke, die Richtungen werden zufällig, kleine Steine verstopfen das Feld.",
            "faq": [
                ("Kann man jedes Spiel gewinnen?", "Nein. Das neue Feld ist zufällig, und manche Bretter sind auch bei guter Technik verloren. Die Strategie hebt die Quote, nicht jede einzelne Runde."),
                ("Unten links oder unten rechts?", "Beides geht. Unten plus links, oder unten plus rechts. Wichtiger ist, die Ecke in der Runde nicht zu wechseln."),
                ("Wie lange bis zur ersten 2048?", "Von wenigen Versuchen bis zu einigen Dutzend, bis die zwei Richtungen sitzen. Danach bleibt 2048 schwer, aber wiederholbar."),
            ],
        },
        "tr": {
            "title": "2048 nasıl kazanılır: sabit köşe ve yalnız iki yön",
            "desc": "2048 taşına giden pratik rehber: bir köşeyi sabitle, iki yönde oyna, 512'den önce bitiren hatalardan kaç.",
            "h1": "2048 nasıl kazanılır",
            "deck": "Kazanmak çoğu zaman iki 1024 taşını birleştirmektir. Şanslı bir çıkış değil, tahta düzenidir. Partilerin çoğu aynı yerde biter: en büyük taş köşeden çıkar, yönler rastgele olur, küçük taşlar alanı tıkar.",
            "faq": [
                ("Her seferinde kazanılır mı?", "Hayır. Yeni kare rastgeledir ve iyi teknikle bile kapanan tahtalar olur. Strateji kazanma oranını yükseltir, her partiyi değil."),
                ("Sol alt mı, sağ alt mı?", "İkisi de olur. Aşağı ve sol, ya da aşağı ve sağ. Önemli olan parti ortasında köşe değiştirmemektir."),
                ("İlk 2048 ne kadar sürer?", "İki yön oturana kadar birkaç denemeden onlarca denemeye. Sonra 2048 zor kalır ama tekrarlanır."),
            ],
        },
        "ko": {
            "title": "2048에서 이기는 법: 모서리 고정과 두 방향",
            "desc": "2048 타일까지의 실전 공략. 모서리를 고정하고, 방향은 두 개만 쓰며, 512 전에 판을 닫는 실수를 피합니다.",
            "h1": "2048에서 이기는 법",
            "deck": "이기는 일은 보통 1024 두 장을 합치는 일입니다. 운 좋은 등장이 아니라 보드의 질서입니다. 진 판은 대개 같습니다. 가장 큰 타일이 모서리를 떠나고, 방향이 흩어지고, 작은 타일이 칸을 막습니다.",
            "faq": [
                ("매번 이길 수 있나요?", "아닙니다. 새 칸은 무작위라 잘해도 막히는 판이 있습니다. 전략은 승률을 올리고, 한 판을 보장하지는 않습니다."),
                ("왼쪽 아래와 오른쪽 아래 중 어디가 나은가요?", "둘 다 됩니다. 아래와 왼쪽, 또는 아래와 오른쪽. 판 중간에 모서리를 바꾸지 않는 편이 더 중요합니다."),
                ("첫 2048까지 얼마나 걸리나요?", "두 방향이 손에 익기까지 몇 판에서 수십 판입니다. 그다음에도 2048은 어렵지만 반복할 수 있습니다."),
            ],
        },
    }
    bodies = {
        "pt": [
            sec("O que você está tentando fazer", f"<p>O 2048 clássico é uma grade 4×4. Cada deslize empurra as peças até a borda; valores iguais que se tocam se fundem uma vez. Depois surge um 2 (cerca de 90%) ou um 4. Você perde quando não resta movimento.</p><p>A vitória aparece no 2048, e a partida pode seguir para 4096 e 8192. A base é a mesma. Pratique no <a href=\"{game('pt','classic-2048')}\">2048 clássico</a>.</p>"),
            sec("A estratégia do canto", "<p>Escolha um canto e deixe nele a peça mais alta a partida inteira. O habitual é embaixo à direita ou embaixo à esquerda. Cada fusão alimenta esse canto.</p><ul><li><strong>Baixo + Direita</strong> — âncora inferior direita</li><li><strong>Baixo + Esquerda</strong> — âncora inferior esquerda</li></ul><p>A direção que afasta a âncora (Cima, se você ancora embaixo) é rara. Um Cima apressado tira o 512 do lugar e derruba uma partida longa.</p>"),
            sec("Monte uma cobra monótona", "<p>Na borda junto ao canto, os valores descem em escada: 2048 no canto, depois 1024, 512, 256, e valores menores para dentro.</p><p>Com a ordem monótona, cada fusão tem casa. Uma peça grande solta no centro obriga a quebrar a fila.</p><p>Antes de deslizar, veja se o movimento conserva a cobra. Uma fusão imediata que desordena a borda costuma ser o lance errado.</p>"),
            sec("Meio de jogo: o espaço é o recurso", "<p>O começo perdoa. A maioria perde entre 256 e 1024, quando um nascimento ruim pede três lances de conserto.</p><ul><li><strong>Funda primeiro o que é pequeno.</strong> Juntar 2 e 4 abre casas sem mover a âncora.</li><li><strong>Não persiga toda fusão.</strong> Quebrar a ordem custa mais do que deixar dois 8 por um turno.</li><li><strong>Deixe uma fileira flexível.</strong> A fileira oposta à cobra é de trabalho. Não a congele com valores que não encaixam.</li></ul>"),
            sec("De 1024 a 2048", f"<p>Com um 1024 fixo perto do canto, falta outro 1024 ao lado e espaço para fundi-los na direção da âncora. O caminho típico é 512+512 na borda, não no centro. Se só resta uma casa, o próximo nascimento pode encerrar a partida: abra espaço antes da fusão final.</p><p>Depois do 2048 as regras não mudam. Os números são maiores e o erro demora mais para consertar. A continuação em inglês está em <a href=\"{SITE}/guides/how-to-reach-4096-8192/\">4096 e 8192</a>.</p>"),
            sec("Erros que encerram cedo", "<ul><li><strong>Usar as quatro direções por igual.</strong> Parece movimento e destrói a forma.</li><li><strong>Tirar a peça máxima “só desta vez”.</strong> Quase nunca volta.</li><li><strong>Fundir para o centro.</strong> As peças grandes ficam sem destino.</li><li><strong>Caçar pontuação.</strong> Um +64 que quebra a borda é prejuízo.</li><li><strong>Enfileirar deslizes depois de um mau nascimento.</strong> Um turno calmo sem fusão vale mais que três no pânico.</li></ul>"),
            sec("Variantes pedem outro plano", f"<p>O canto vale para o 4×4 e para a maioria dos temas (cupcakes, gatos). Não vale em hexágono, bombas ou Flappy 2048. Se o clássico já sai, siga para o <a href=\"{gurl('pt','10-2048-variants-2026')}\">guia de variantes</a>.</p>"),
        ],
        "de": [
            sec("Was du eigentlich tust", f"<p>Das klassische 2048 ist ein 4×4-Feld. Jeder Zug schiebt die Steine an den Rand; gleiche Nachbarn verschmelzen einmal. Danach erscheint eine 2 (etwa 90 %) oder eine 4. Verloren ist, wenn kein Zug mehr geht.</p><p>Der Gewinnbildschirm kommt bei 2048, danach geht es weiter zu 4096 und 8192. Dieselbe Basis. Üben auf <a href=\"{game('de','classic-2048')}\">2048 klassisch</a>.</p>"),
            sec("Die Eckenstrategie", "<p>Wähle eine Ecke und lass den höchsten Stein die ganze Runde dort. Meist unten rechts oder unten links. Jede Verbindung füttert diese Ecke.</p><ul><li><strong>Unten + Rechts</strong> — Anker unten rechts</li><li><strong>Unten + Links</strong> — Anker unten links</li></ul><p>Die Richtung weg vom Anker (Oben, wenn du unten ankerst) bleibt selten. Ein ungeduldiges Oben zieht die 512 aus der Ecke und kippt eine lange Runde.</p>"),
            sec("Eine monotone Schlange bauen", "<p>An der Kante neben der Ecke fallen die Werte treppab: 2048 in der Ecke, dann 1024, 512, 256, und kleinere Werte nach innen.</p><p>Ist die Reihe monoton, hat jede Verbindung einen Platz. Ein großer Stein in der Mitte zwingt zum Aufbrechen.</p><p>Vor jedem Zug prüfen, ob die Schlange bleibt. Eine sofortige Verbindung, die die Kante zerlegt, ist meist der falsche Zug.</p>"),
            sec("Mittspiel: Platz ist die Ressource", "<p>Der Anfang verzeiht. Die meisten Niederlagen liegen zwischen 256 und 1024, wenn ein schlechter neuer Stein drei Reparaturzüge braucht.</p><ul><li><strong>Zuerst Kleines verbinden.</strong> 2 und 4 frei machen, ohne den Anker zu bewegen.</li><li><strong>Nicht jede Verbindung jagen.</strong> Die Ordnung zu brechen kostet mehr, als zwei 8er einen Zug liegen zu lassen.</li><li><strong>Eine flexible Reihe lassen.</strong> Die Reihe gegenüber der Schlange ist Arbeitsfläche. Nicht mit unvereinbaren Werten einfrieren.</li></ul>"),
            sec("Von 1024 auf 2048", f"<p>Sitzt eine 1024 an der Ecke, brauchst du eine zweite daneben und Platz, sie zum Anker zu schieben. Der typische Weg ist 512+512 an der Kante, nicht in der Mitte. Bleibt nur ein Loch, kann der nächste Stein die Runde beenden: erst Luft schaffen.</p><p>Nach 2048 gelten dieselben Regeln. Die Zahlen sind größer, der Fehler heilt langsamer. Die englische Fortsetzung: <a href=\"{SITE}/guides/how-to-reach-4096-8192/\">4096 und 8192</a>.</p>"),
            sec("Fehler, die zu früh enden", "<ul><li><strong>Alle vier Richtungen gleich oft.</strong> Wirkt aktiv und zerstört die Form.</li><li><strong>Den größten Stein „nur diesmal“ herausziehen.</strong> Er kommt selten zurück.</li><li><strong>Zur Mitte verbinden.</strong> Große Steine haben kein Ziel mehr.</li><li><strong>Punkte jagen.</strong> Ein +64, das die Kante bricht, ist ein Verlust.</li><li><strong>Nach einem schlechten neuen Stein weiterwischen.</strong> Ein ruhiger Zug ohne Verbindung schlägt drei Panikzüge.</li></ul>"),
            sec("Varianten brauchen einen anderen Plan", f"<p>Die Ecke gilt für 4×4 und die meisten Themen (Cupcakes, Katzen). Nicht für Sechsecke, Bomben oder Flappy 2048. Danach der <a href=\"{gurl('de','10-2048-variants-2026')}\">Varianten-Guide</a>.</p>"),
        ],
        "tr": [
            sec("Aslında ne yapıyorsun", f"<p>Klasik 2048, 4×4 bir alandır. Her kaydırma taşları kenara iter; değen eşitler bir kez birleşir. Sonra bir 2 (yaklaşık %90) veya 4 çıkar. Hamle kalmayınca kaybedersin.</p><p>Kazanma ekranı 2048'de gelir, parti 4096 ve 8192'ye sürebilir. Temel aynıdır. <a href=\"{game('tr','classic-2048')}\">Klasik 2048</a> üzerinde çalış.</p>"),
            sec("Köşe stratejisi", "<p>Bir köşe seç ve en yüksek taşı parti boyunca orada tut. Çoğu kişi sağ alt veya sol alt kullanır. Her birleşme o köşeyi besler.</p><ul><li><strong>Aşağı + Sağ</strong> — sağ alt çıpa</li><li><strong>Aşağı + Sol</strong> — sol alt çıpa</li></ul><p>Çıpayı uzaklaştıran yön (aşağıda çıpa varsa Yukarı) seyrek kalır. Acele bir Yukarı, 512'yi yerinden alır ve uzun partiyi bozar.</p>"),
            sec("Tekdüze bir yılan kur", "<p>Köşeye bitişik kenarda değerler merdiven iner: köşede 2048, sonra 1024, 512, 256, içeriye doğru daha küçükler.</p><p>Sıra tekdüze ise her birleşmenin yeri vardır. Ortada boşta duran büyük taş sırayı kırmaya zorlar.</p><p>Kaydırırken hamle yılanı koruyor mu, ona bak. Kenarı dağıtan anlık birleşme çoğu zaman yanlış hamledir.</p>"),
            sec("Oyun ortası: boşluk kaynaktır", "<p>Başlangıç affeder. Kayıpların çoğu 256 ile 1024 arasındadır; kötü beliren bir taş üç onarım hamlesi ister.</p><ul><li><strong>Önce küçükleri birleştir.</strong> 2 ve 4, çıpayı oynatmadan kare açar.</li><li><strong>Her birleşmenin peşine düşme.</strong> Düzeni bozmak, iki 8'i bir tur bırakmaktan pahalıdır.</li><li><strong>Esnek bir satır bırak.</strong> Yılanın karşı satırı çalışma alanıdır; uymayan değerlerle kilitleme.</li></ul>"),
            sec("1024'ten 2048'e", f"<p>Köşede sabit bir 1024 varsa yanında ikinci bir 1024 ve onları çıpa yönünde birleştirecek yer gerekir. Tipik yol kenarda 512+512'tir, ortada değil. Tek boş kare kaldıysa sonraki beliren taş partiyi kapatabilir: son birleşmeden önce yer aç.</p><p>2048'den sonra kurallar değişmez. Sayılar büyür, hata daha yavaş düzelir. İngilizce devam: <a href=\"{SITE}/guides/how-to-reach-4096-8192/\">4096 ve 8192</a>.</p>"),
            sec("Erken bitiren hatalar", "<ul><li><strong>Dört yönü eşit kullanmak.</strong> Hareket hissi verir, biçimi bozar.</li><li><strong>En büyük taşı “yalnız bu sefer” çıkarmak.</strong> Nadiren geri gelir.</li><li><strong>Ortaya doğru birleştirmek.</strong> Büyük taşların gidecek yeri kalmaz.</li><li><strong>Skoru kovalamak.</strong> Kenarı kıran bir +64 zarardır.</li><li><strong>Kötü beliren bir taştan sonra art arda kaydırmak.</strong> Birleşmesiz sakin bir tur, üç panik kaydırmasından iyidir.</li></ul>"),
            sec("Çeşitler başka plan ister", f"<p>Köşe, 4×4 ve çoğu tema (cupcake, kedi) için geçerlidir. Altıgen, bomba veya Flappy 2048 için geçmez. Klasik oturunca <a href=\"{gurl('tr','10-2048-variants-2026')}\">çeşit rehberine</a> geç.</p>"),
        ],
        "ko": [
            sec("실제로 하는 일", f"<p>클래식 2048은 4×4입니다. 한 번 밀면 타일이 그 방향 끝까지 가고, 같은 숫자가 닿으면 한 번만 합쳐집니다. 그다음 빈 칸에 2(약 90%)나 4가 나옵니다. 둘 수 있는 수가 없으면 집니다.</p><p>승리 화면은 2048에서 뜨고, 그 뒤 4096과 8192로 이어갈 수 있습니다. 기본은 같습니다. <a href=\"{game('ko','classic-2048')}\">클래식 2048</a>에서 연습하세요.</p>"),
            sec("모서리 전략", "<p>모서리 하나를 정하고, 가장 큰 타일을 판이 끝날 때까지 거기에 둡니다. 대개 오른쪽 아래나 왼쪽 아래입니다. 합치기는 그 모서리로 모읍니다.</p><ul><li><strong>아래 + 오른쪽</strong> — 오른쪽 아래 고정</li><li><strong>아래 + 왼쪽</strong> — 왼쪽 아래 고정</li></ul><p>고정점에서 멀어지는 방향(아래를 고정했다면 위)은 드물어야 합니다. 조급한 위 한 번이 512를 빼고 긴 판을 무너뜨립니다.</p>"),
            sec("단조로운 뱀을 만들기", "<p>모서리에 붙은 변에서는 숫자가 계단처럼 내려갑니다. 모서리에 2048, 그다음 1024, 512, 256, 안쪽은 더 작게.</p><p>한 방향으로 크기가 맞으면 다음 합칠 자리가 분명합니다. 가운데에 큰 타일이 뜨면 줄을 쪼개야 합니다.</p><p>밀기 전에 그 수가 뱀을 지키는지 보세요. 지금 합쳐도 변의 순서가 깨지면 대개 틀린 수입니다.</p>"),
            sec("중반에는 빈 칸이 자원", "<p>초반은 빈 칸이 많아 나쁜 등장도 흡수합니다. 많이 지는 구간은 256에서 1024 사이입니다. 빈 칸이 줄고, 나쁜 한 칸을 고치는 데 세 수가 들 수 있습니다.</p><ul><li><strong>작은 타일부터 합칩니다.</strong> 2와 4를 합치면 고정점을 움직이지 않고 칸이 돌아옵니다.</li><li><strong>모든 합치기를 쫓지 않습니다.</strong> 순서를 깨는 합치기는 8을 한 턴 두는 것보다 손해입니다.</li><li><strong>작업용 한 줄을 남깁니다.</strong> 뱀 반대편은 정리 중인 줄입니다. 맞지 않는 숫자로 굳히지 마세요.</li></ul>"),
            sec("1024에서 2048로", f"<p>1024가 모서리 근처에 고정되면, 옆에 또 하나의 1024를 만들고 모서리 쪽으로 합칠 자리가 필요합니다. 전형적인 길은 가운데가 아니라 변 위의 512+512입니다. 빈 칸이 하나면 다음 등장으로 끝날 수 있으니, 마지막 합치기 전에 작은 타일을 정리하세요.</p><p>2048 이후에도 규칙은 같습니다. 숫자가 커서 모서리를 무너뜨리면 회복이 깁니다. 영어 후속 글: <a href=\"{SITE}/guides/how-to-reach-4096-8192/\">4096과 8192</a>.</p>"),
            sec("일찍 끝나는 실수", "<ul><li><strong>네 방향을 고르게 쓰기.</strong> 움직이는 느낌은 나지만 형태가 깨집니다.</li><li><strong>가장 큰 타일을 “이번만” 빼기.</strong> 대부분 돌아가지 않습니다.</li><li><strong>가운데로 합치기.</strong> 큰 타일이 갈 곳이 없습니다.</li><li><strong>형태보다 점수.</strong> 변을 깨는 +64는 손해입니다.</li><li><strong>나쁜 등장 직후 연타.</strong> 합치지 않는 차분한 한 수가 조급한 세 수보다 낫습니다.</li></ul>"),
            sec("변형은 다른 절차", f"<p>모서리 전략은 표준 4×4와 컵케이크, 고양이 같은 그림 교체에 씁니다. 육각, 폭탄, 플래피 2048에서는 무너집니다. 클래식을 넘겼다면 <a href=\"{gurl('ko','10-2048-variants-2026')}\">변형 가이드</a>로 가세요.</p>"),
        ],
    }
    for loc, meta in packs.items():
        body = "".join(bodies[loc])
        text = page(loc, "how-to-beat-2048", meta["title"], meta["desc"], meta["h1"], meta["deck"], body, meta["faq"])
        path = ROOT / loc / "guides" / "how-to-beat-2048" / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print("wrote", path)


def write_variants() -> None:
    # slug, icon, and per-locale (name is shared, then label, tag, paragraph, detail)
    cards = [
        ("flower-field", "🌼", "2048 Flower Field", {
            "pt": ("Regras · progresso", "A mesma fusão, outro motivo para continuar", "Deslizar e os 2/4 funcionam como no original. A diferença é o caderno: na primeira vez em certos níveis, o jogo anota uma mensagem curta.", "Para quem joga pelo avanço. Pule se quiser uma partida sem interrupção."),
            "de": ("Regeln · Fortschritt", "Dieselbe Verbindung, ein anderer Grund weiterzuspielen", "Schieben und die 2/4 funktionieren wie im Original. Der Unterschied sind die Notizen: beim ersten Erreichen bestimmter Stufen speichert das Spiel eine kurze Nachricht.", "Für Fortschritt und Stimmung. Überspringen, wenn der Fluss nicht reißen soll."),
            "tr": ("Kurallar · ilerleme", "Aynı birleşme, devam etmek için başka neden", "Kaydırma ve 2/4 orijinaldeki gibi çalışır. Fark defterdir: belirli seviyelere ilk ulaşışta oyun kısa bir mesaj not eder.", "İlerleme ve hava için. Kesintisiz akış istiyorsan geç."),
            "ko": ("규칙 · 진행", "합치기는 같고, 계속하는 이유가 다름", "밀기와 2/4는 원본과 같습니다. 차이는 기록입니다. 특정 단계에 처음 닿으면 짧은 메시지가 남습니다.", "진행과 분위기를 원할 때. 끊김 없는 판을 원하면 건너뛰세요."),
        }),
        ("2048-cats", "🐱", "2048 Cats", {
            "pt": ("Tema", "Gatos no lugar do número", "Do filhote de rua ao Gato Real, cada fusão é um personagem. Não há regra nova.", "Para um objetivo visível. Pule se você só quer regras diferentes."),
            "de": ("Thema", "Katzen statt Zahlen", "Vom Straßenkätzchen zur Königskatze ist jede Stufe eine Figur. Keine neue Regel.", "Für ein sichtbares Ziel. Überspringen, wenn nur neue Regeln zählen."),
            "tr": ("Tema", "Sayının yerinde kediler", "Sokak yavrusundan Kraliyet Kedisine her basamak bir karakterdir. Yeni kural yok.", "Görünür bir hedef için. Yalnız yeni kural arıyorsan geç."),
            "ko": ("테마", "숫자 대신 고양이", "골목 고양이에서 왕실 고양이까지, 각 단계는 캐릭터입니다. 새 규칙은 없습니다.", "보이는 목표가 필요할 때. 규칙만 다르길 원하면 건너뛰세요."),
        }),
        ("byd-cars", "🚗", "2048 BYD Cars", {
            "pt": ("Tema · gama", "A cadeia de fusão é a linha BYD", "Regras clássicas. As peças são modelos BYD, e subir se lê como avançar na gama.", "Para quem acompanha carros. Pule se queria outras regras."),
            "de": ("Thema · Palette", "Die Kette ist die BYD-Palette", "Klassische Regeln. Die Steine sind BYD-Modelle, Aufsteigen liest sich als Palette.", "Für Auto-Interessierte. Überspringen, wenn andere Regeln das Ziel waren."),
            "tr": ("Tema · gam", "Birleşme zinciri BYD gamıdır", "Klasik kurallar. Taşlar BYD modelleridir, yükselmek gamda ilerlemek gibi okunur.", "Arabayı takip eden için. Başka kural istiyorsan geç."),
            "ko": ("테마 · 라인업", "합치는 사다리는 BYD 라인업", "클래식 규칙. 타일은 BYD 모델이고, 올라가는 일은 라인업을 오르는 일로 읽힙니다.", "차를 아는 사람에게. 다른 규칙을 원하면 건너뛰세요."),
        }),
        ("2048-minecraft", "🟩", "2048 Minecraft", {
            "pt": ("Tema", "Blocos no lugar dos números", "Terra, pedra, minérios: a cadeia sobe por materiais no estilo Minecraft. Sem esse contexto, é um tema de blocos.", "Para quem joga Minecraft. Pule se esse mundo não diz nada."),
            "de": ("Thema", "Blöcke statt Zahlen", "Erde, Stein, Erze: die Kette steigt durch Materialien im Minecraft-Stil. Ohne den Kontext ist es ein Blockthema.", "Für Minecraft-Spielende. Überspringen, wenn die Welt nichts sagt."),
            "tr": ("Tema", "Sayının yerinde bloklar", "Toprak, taş, cevher: zincir Minecraft tarzı malzemelerle yükselir. O bağlam yoksa blok temasıdır.", "Minecraft oynayan için. O dünya bir şey söylemiyorsa geç."),
            "ko": ("테마", "숫자 대신 블록", "흙, 돌, 광석. 사다리는 마인크래프트식 재료로 오릅니다. 그 맥락이 없으면 블록 테마입니다.", "마인크래프트를 하는 사람에게. 그 세계가 낯설면 건너뛰세요."),
        }),
        ("out-of-control-ark", "🚢", "Out of Control Ark", {
            "pt": ("Regras", "Fundir é o jeito de continuar vivo", "Continua 4×4, mas peças altas podem virar bombas com contagem. No zero, o casco leva dano. Às vezes vale sacrificar o canto perfeito para parar um timer.", "Para tensão depois da base. Pule se você quer uma partida calma. Este título fica só em inglês no hub."),
            "de": ("Regeln", "Verbinden heißt überleben", "Weiterhin 4×4, aber hohe Steine können Bomben mit Countdown werden. Bei null nimmt der Rumpf Schaden. Manchmal muss die perfekte Ecke einem Timer weichen.", "Für Spannung nach den Grundlagen. Überspringen, wenn die Runde ruhig bleiben soll. Der Titel liegt auf dem Hub nur auf Englisch."),
            "tr": ("Kurallar", "Birleştirmek hayatta kalmaktır", "4×4 durur, ama yüksek taşlar geri sayımlı bomba olabilir. Sıfırda gövde hasar alır. Bazen zamanlayıcıyı durdurmak için kusursuz köşeyi bırakmak gerekir.", "Temelden sonra gerilim için. Sakin parti istiyorsan geç. Bu başlık hub'da yalnız İngilizcedir."),
            "ko": ("규칙", "합치는 일이 살아남는 방법", "여전히 4×4지만, 높은 타일은 카운트다운 폭탄이 될 수 있습니다. 0이 되면 선체가 피해를 입습니다. 타이머를 멈추려고 완벽한 모서리를 포기할 때도 있습니다.", "기본 다음에 긴장감을 원할 때. 차분한 판을 원하면 건너뛰세요. 이 작품은 허브에서 영어판만 있습니다."),
        }),
        ("hex-2048", "⬡", "Hex 2048", {
            "pt": ("Tabuleiro", "O hexágono anula o canto", "Seis direções e nenhum canto estável. Cada lance válido cria duas peças, não uma. Se o clássico já chega a 1024, aqui a disposição se reaprende.", "Para quem acha o clássico previsível demais. Pule se um erro barato é o que você quer."),
            "de": ("Feld", "Das Sechseck hebt die Ecke auf", "Sechs Richtungen, keine stabile Ecke. Jeder gültige Zug erzeugt zwei Steine, nicht einen. Wer im Klassiker oft 1024 schafft, lernt hier die Ordnung neu.", "Für alle, denen der Klassiker zu schematisch ist. Überspringen, wenn ein Fehler billig bleiben soll."),
            "tr": ("Tahta", "Altıgen köşeyi iptal eder", "Altı yön, sabit köşe yok. Geçerli her hamle bir değil iki taş çıkarır. Klasikte sık 1024'e varan burada dizilimi yeniden öğrenir.", "Klasiği fazla kalıplı bulan için. Ucuz bir hata istiyorsan geç."),
            "ko": ("보드", "육각형은 모서리를 없앰", "방향은 여섯이고 안정된 모서리가 없습니다. 유효한 수마다 타일이 하나가 아니라 두 개 생깁니다. 클래식에서 1024를 자주 만드는 사람은 여기서 배치를 다시 배웁니다.", "클래식이 너무 정해져 있을 때. 실수 비용이 작기를 원하면 건너뛰세요."),
        }),
        ("flappy-2048", "🐦", "Flappy 2048", {
            "pt": ("Regras · híbrido", "Dois jeitos de perder: o cano ou o tabuleiro cheio", "Não é um fundo de pássaro sobre o 2048. Desviar na vertical e fundir dividem a atenção. Quase não há turno parado.", "Para ritmo de arcade. Pule se você prefere otimizar devagar."),
            "de": ("Regeln · Hybrid", "Zwei Niederlagen: Röhre oder volles Feld", "Kein Vogel-Hintergrund auf der 2048-Oberfläche. Vertikal ausweichen und verbinden teilen die Aufmerksamkeit. Fast kein ruhiger Zug.", "Für Arcade-Tempo. Überspringen, wenn du langsam optimieren willst."),
            "tr": ("Kurallar · hibrit", "İki yenilgi: boru veya dolu tahta", "2048 arayüzünün üstüne kuş fonu değil. Dikey kaçınma ve birleştirme dikkati böler. Neredeyse duran tur yoktur.", "Arcade temposu için. Yavaş optimize etmeyi seviyorsan geç."),
            "ko": ("규칙 · 혼합", "지는 길이 둘: 파이프 또는 가득 찬 보드", "2048 화면 위의 새 배경이 아닙니다. 세로로 피하고 합치는 일이 주의를 나눕니다. 멈추는 턴이 거의 없습니다.", "아케이드 속도를 원할 때. 천천히 최적화하고 싶으면 건너뛰세요."),
        }),
        ("2048-remastered", "🎮", "2048 Remastered", {
            "pt": ("Regras · desfazer", "Regras clássicas; desfazer muda a decisão", "A diferença é um desfazer limitado. O original não volta atrás, e isso faz o risco. Desfazer abre ensaio e tira essa tensão.", "Para estudar a disposição. Pule se o irreversível é justamente o ponto."),
            "de": ("Regeln · Rückgängig", "Klassische Regeln; Rückgängig ändert die Entscheidung", "Der Unterschied ist ein begrenztes Rückgängig. Das Original nimmt Züge nicht zurück, und genau das ist das Risiko.", "Zum Lernen der Ordnung. Überspringen, wenn die Endgültigkeit der Reiz ist."),
            "tr": ("Kurallar · geri al", "Klasik kurallar; geri alma kararı değiştirir", "Fark, sınırlı bir geri almadır. Orijinal geri gitmez ve risk budur. Geri alma denemeyi açar, o gerilimi alır.", "Dizilimi öğrenmek için. Geri dönülmezlik tam da zevkinse geç."),
            "ko": ("규칙 · 실행 취소", "클래식 규칙. 실행 취소가 판단을 바꿈", "차이는 제한된 실행 취소입니다. 원본은 수를 되돌리지 않고, 그 비가역이 위험입니다.", "배치를 배울 때. 되돌릴 수 없음이 재미라면 건너뛰세요."),
        }),
        ("2048-cupcakes", "🧁", "2048 Cupcakes", {
            "pt": ("Tema", "O modelo do tema, mais legível que muitos clones", "Regras clássicas; os números viram níveis de cupcake. A cor marca o salto melhor do que muita cópia. O canto continua valendo.", "Para uma primeira partida. Pule se você queria outras regras: prove Ark ou Hex."),
            "de": ("Thema", "Die Themenvorlage, lesbarer als viele Klone", "Klassische Regeln; Zahlen werden Cupcake-Stufen. Farbe zeigt den Sprung deutlicher als viele Kopien. Die Ecke gilt weiter.", "Für eine erste Runde. Überspringen, wenn andere Regeln das Ziel waren: Ark oder Hex."),
            "tr": ("Tema", "Tema kalıbı, birçok kopyadan okunaklı", "Klasik kurallar; sayılar cupcake seviyesi olur. Renk sıçramayı birçok kopyadan iyi gösterir. Köşe durur.", "İlk parti için. Başka kural istiyorsan geç: Ark veya Hex."),
            "ko": ("테마", "테마의 기준, 많은 복제보다 읽기 쉬움", "클래식 규칙. 숫자가 컵케이크 단계가 됩니다. 색이 단계 차이를 많은 복제보다 잘 보여 줍니다. 모서리는 그대로입니다.", "첫 판에. 다른 규칙을 원하면 건너뛰고 Ark나 Hex를 보세요."),
        }),
        ("taylor-swift-2048", "🎤", "Taylor Swift 2048", {
            "pt": ("Tema · fãs", "O motivo passa da pontuação para o próximo nível", "As peças seguem eras e álbuns. Para quem acompanha, cada passo é um símbolo. Para o resto, é um tema genérico. Zero regra nova.", "Para fãs de Taylor Swift. Pule se o tema não acrescenta nada."),
            "de": ("Thema · Fans", "Der Antrieb wandert von Punkten zur nächsten Stufe", "Die Steine folgen Eras und Alben. Für Fans ist jeder Schritt ein Zeichen. Für alle anderen ein allgemeines Thema. Keine neue Regel.", "Für Taylor-Swift-Fans. Überspringen, wenn das Thema nichts hinzufügt."),
            "tr": ("Tema · hayran", "Gerekçe skordan sonraki seviyeye kayar", "Taşlar dönem ve albümleri izler. Takip eden için her adım bir simgedir. Diğerleri için genel bir temadır. Yeni kural yok.", "Taylor Swift hayranları için. Tema bir şey katmıyorsa geç."),
            "ko": ("테마 · 팬", "이유가 점수에서 다음 단계로 옮겨감", "타일은 시대와 앨범을 따릅니다. 팬에게 각 단계는 상징입니다. 그 외에는 일반적인 테마입니다. 새 규칙은 없습니다.", "테일러 스위프트 팬에게. 테마가 더해 주는 것이 없으면 건너뛰세요."),
        }),
    ]
    chrome = {
        "pt": {
            "title": "10 variantes de 2048 em 2026: regras, tabuleiro e temas",
            "desc": "Trocar o desenho não cria uma variante. Este guia separa 10 jogos pelo que muda de verdade: regras, tabuleiro ou só o tema.",
            "h1": "10 variantes de 2048 em 2026",
            "deck": "Muitos jogos usam o nome 2048 e só trocam os números por gatos ou cupcakes. As regras continuam as de 2014. Isso é tema, não variante. Vale o tempo o que muda a vitória, a forma do tabuleiro ou o ritmo.",
            "intro_h": "Original, tema ou variante",
            "intro": f"O 2048 clássico é um ciclo: deslizar em quatro direções, fundir iguais, fazer surgir uma peça, perder se a grade enche. Não é variante: é a referência. Pratique em <a href=\"{game('pt','classic-2048')}\">2048 clássico</a> antes de comparar.",
            "buckets": [
                "<strong>Regras</strong> — a fusão continua familiar, mas tempo, vida, desfazer ou objetivos mudam a prioridade.",
                "<strong>Tabuleiro</strong> — a forma ou as direções mudam, e a mesma soma vira outro quebra-cabeça.",
                "<strong>Temas</strong> — as regras são as originais. O interesse é visual.",
            ],
            "faq": [
                ("Um tema novo vale a pena?", "Vale se você quer um gancho visual. Não vale se você busca regras novas: um tema puro não ensina o que o clássico já ensina. Flower Field e Out of Control Ark mudam a experiência. Cats, BYD e Minecraft continuam temas."),
                ("Todas usam as mesmas regras?", "Os temas, sim. Hex muda a grade e quantas peças nascem. Ark acrescenta bombas e casco. Flappy acrescenta o voo. Remastered acrescenta desfazer."),
                ("Funciona no celular?", "Todos rodam no navegador, sem download. Hex e Flappy pedem mais precisão numa tela pequena."),
            ],
        },
        "de": {
            "title": "10 Varianten von 2048 im Jahr 2026: Regeln, Feld und Themen",
            "desc": "Ein anderes Bild macht noch keine Variante. Dieser Guide sortiert 10 Spiele danach, was sich wirklich ändert: Regeln, Feld oder nur das Thema.",
            "h1": "10 Varianten von 2048 im Jahr 2026",
            "deck": "Viele Spiele tragen den Namen 2048 und tauschen nur Zahlen gegen Katzen oder Cupcakes. Die Regeln bleiben die von 2014. Das ist ein Thema, keine Variante. Zeit verdient, was Sieg, Feldform oder Tempo ändert.",
            "intro_h": "Original, Thema oder Variante",
            "intro": f"Das klassische 2048 ist eine Schleife: in vier Richtungen schieben, Gleiches verbinden, einen Stein erscheinen lassen, verlieren wenn das Feld voll ist. Das ist keine Variante, das ist die Referenz. Zuerst <a href=\"{game('de','classic-2048')}\">2048 klassisch</a>.",
            "buckets": [
                "<strong>Regeln</strong> — Verbinden bleibt vertraut, aber Zeit, Leben, Rückgängig oder Ziele ändern die Priorität.",
                "<strong>Feld</strong> — Form oder Richtungen ändern sich, und dieselbe Summe wird ein anderes Rätsel.",
                "<strong>Themen</strong> — die Regeln sind die originalen. Der Reiz ist visuell.",
            ],
            "faq": [
                ("Lohnt ein reines Thema?", "Ja, wenn du einen visuellen Anker willst. Nein, wenn du neue Regeln suchst. Flower Field und Out of Control Ark ändern das Spiel. Cats, BYD und Minecraft bleiben Themen."),
                ("Haben alle dieselben Regeln?", "Themen ja. Hex ändert das Feld und wie viele Steine erscheinen. Ark fügt Bomben und Rumpf hinzu. Flappy fügt den Flug hinzu. Remastered fügt Rückgängig hinzu."),
                ("Geht das auf dem Handy?", "Alle laufen im Browser, ohne Download. Hex und Flappy brauchen auf kleinem Schirm mehr Genauigkeit."),
            ],
        },
        "tr": {
            "title": "2026'da 10 adet 2048 çeşidi: kurallar, tahta ve temalar",
            "desc": "Çizimi değiştirmek çeşit yaratmaz. Bu rehber 10 oyunu gerçekten değişen şeye göre ayırır: kurallar, tahta veya yalnız tema.",
            "h1": "2026'da 10 adet 2048 çeşidi",
            "deck": "Birçok oyun 2048 adını kullanır ve sayıları yalnız kedi veya cupcake ile değiştirir. Kurallar 2014'tekilerdir. Bu temadır, çeşit değil. Zamanı hak eden, zaferi, tahta biçimini veya tempoyu değiştirendir.",
            "intro_h": "Orijinal, tema veya çeşit",
            "intro": f"Klasik 2048 bir döngüdür: dört yönde kaydır, eşitleri birleştir, bir taş çıkar, alan dolunca kaybet. Bu çeşit değildir, referanstır. Önce <a href=\"{game('tr','classic-2048')}\">klasik 2048</a>.",
            "buckets": [
                "<strong>Kurallar</strong> — birleşme tanıdık kalır, ama süre, can, geri alma veya hedefler önceliği değiştirir.",
                "<strong>Tahta</strong> — biçim veya yönler değişir, aynı toplam başka bir bulmaca olur.",
                "<strong>Temalar</strong> — kurallar orijinaldir. İlgi görseldir.",
            ],
            "faq": [
                ("Salt bir tema değer mi?", "Görsel bir tutamak istiyorsan evet. Yeni kural arıyorsan hayır. Flower Field ve Out of Control Ark deneyimi değiştirir. Cats, BYD ve Minecraft tema kalır."),
                ("Hepsi aynı kuralları mı kullanır?", "Temalar evet. Hex ızgarayı ve kaç taş çıktığını değiştirir. Ark bomba ve gövde ekler. Flappy uçuş ekler. Remastered geri alma ekler."),
                ("Telefonda çalışır mı?", "Hepsi tarayıcıda, indirmeden çalışır. Hex ve Flappy küçük ekranda daha çok isabet ister."),
            ],
        },
        "ko": {
            "title": "2026년 2048 변형 10선: 규칙, 보드, 테마",
            "desc": "그림을 바꾼다고 변형이 되지는 않습니다. 이 글은 10개 작품을 실제로 바뀌는 것, 규칙·보드·테마로 나눕니다.",
            "h1": "2026년 2048 변형 10선",
            "deck": "2048이라는 이름을 단 게임 가운데 상당수는 숫자를 고양이나 컵케이크로 바꾼 것뿐입니다. 규칙은 2014년 그대로입니다. 그건 테마이지 변형이 아닙니다. 시간을 쓸 만한 것은 승리 조건, 보드 모양, 또는 리듬이 바뀌는 작품입니다.",
            "intro_h": "원본, 테마, 변형",
            "intro": f"클래식 2048은 순환입니다. 네 방향으로 밀고, 같은 것을 합치고, 타일을 하나 내고, 판이 차면 집니다. 이건 변형이 아니라 기준입니다. 먼저 <a href=\"{game('ko','classic-2048')}\">클래식 2048</a>을 하세요.",
            "buckets": [
                "<strong>규칙</strong> — 합치기는 익숙하지만, 시간·생명·실행 취소·목표가 우선순위를 바꿉니다.",
                "<strong>보드</strong> — 모양이나 방향이 바뀌고, 같은 덧셈이 다른 퍼즐이 됩니다.",
                "<strong>테마</strong> — 규칙은 원본입니다. 관심은 그림에 있습니다.",
            ],
            "faq": [
                ("테마만 바꾼 것도 할 만한가요?", "눈에 걸리는 그림이 필요하면 그렇습니다. 새 규칙을 찾으면 아닙니다. Flower Field와 Out of Control Ark는 경험을 바꿉니다. Cats, BYD, Minecraft는 테마로 남습니다."),
                ("전부 같은 규칙인가요?", "테마는 그렇습니다. Hex는 격자와 나오는 타일 수를 바꿉니다. Ark는 폭탄과 선체를 더합니다. Flappy는 비행을 더합니다. Remastered는 실행 취소를 더합니다."),
                ("휴대폰에서 되나요?", "모두 브라우저에서, 설치 없이 됩니다. Hex와 Flappy는 작은 화면에서 더 정확한 조작이 필요합니다."),
            ],
        },
    }
    for loc, meta in chrome.items():
        bits = [
            sec(meta["intro_h"], "<p>" + meta["intro"] + "</p><ul>" + "".join(f"<li>{b}</li>" for b in meta["buckets"]) + "</ul>")
        ]
        for i, (slug, icon, name, loc_rows) in enumerate(cards, start=1):
            label, tag, para, detail = loc_rows[loc]
            url = game(loc, slug)
            bits.append(
                f'<section class="game-card"><span class="variant-label">{html.escape(label)}</span>'
                f'<h2><span class="num">{i}</span><span class="game-icon">{icon}</span> '
                f'<a href="{url}">{html.escape(name)}</a></h2>'
                f'<p class="tagline">{html.escape(tag)}</p><p>{html.escape(para)}</p>'
                f'<p class="detail">{html.escape(detail)}</p></section>'
            )
        back = {
            "pt": "Como ganhar no 2048",
            "de": "2048 gewinnen",
            "tr": "2048 nasıl kazanılır",
            "ko": "2048에서 이기는 법",
        }[loc]
        bits.append(
            f'<footer class="article-footer"><p><a href="{gurl(loc, "how-to-beat-2048")}">{html.escape(back)}</a></p></footer>'
        )
        text = page(loc, "10-2048-variants-2026", meta["title"], meta["desc"], meta["h1"], meta["deck"], "".join(bits), meta["faq"])
        path = ROOT / loc / "guides" / "10-2048-variants-2026" / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print("wrote", path)


def patch_existing_hreflang() -> None:
    bases = [ROOT, *(ROOT / loc for loc in ("ja", "es", "fr", "it"))]
    for slug in SLUGS:
        block = hrefs(slug)
        for base in bases:
            path = base / "guides" / slug / "index.html"
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            stripped = re.sub(r'\s*<link rel="alternate" hreflang="[^"]*"[^>]*>\s*', "\n", text)
            if "<head>" not in stripped:
                continue
            stripped = stripped.replace("<head>", "<head>\n" + block + "\n", 1)
            path.write_text(stripped, encoding="utf-8")
            print("hreflang", path.relative_to(ROOT))


def main() -> None:
    write_howto()
    write_variants()
    patch_existing_hreflang()


if __name__ == "__main__":
    main()
