#!/usr/bin/env python3
"""Game-page shell copy for pt / de / tr / ko (blocks not covered by sync replace tables)."""
from __future__ import annotations

import re

from locale_wave2 import HUB_META, LOCALES

SITE = "https://2048hub.com"

_CUPCAKES_XMAS = {
    "pt": """<article class="game-explanation">
      <h2 class="important">Como jogar 2048 Cupcakes de Natal:</h2>
      <p>Use as <strong>setas</strong> para deslizar os cupcakes. Quando dois iguais se tocam, <strong>viram um doce festivo maior!</strong> Continue fundindo até a <strong>peça 2048</strong>.</p>
      <p>O clássico 2048 com tema natalino — viciante e perfeito nas férias.</p>
    </article>""",
    "de": """<article class="game-explanation">
      <h2 class="important">So spielst du 2048 Cupcakes Weihnachten:</h2>
      <p>Mit den <strong>Pfeiltasten</strong> schiebst du Cupcakes. Gleiche Designs <strong>verschmelzen</strong> zu einem größeren Festtagstreat — bis zum <strong>2048-Stein</strong>.</p>
      <p>Klassisches 2048 mit Weihnachtsflair — perfekt in der Adventszeit.</p>
    </article>""",
    "tr": """<article class="game-explanation">
      <h2 class="important">2048 Cupcakes Noel nasıl oynanır:</h2>
      <p><strong>Ok tuşlarıyla</strong> cupcake'leri kaydır. Aynı tasarımlar dokununca <strong>birleşir</strong>; <strong>2048 taşına</strong> kadar devam et.</p>
      <p>Klasik 2048, Noel temasıyla — tatilde oynamalık bulmaca.</p>
    </article>""",
    "ko": """<article class="game-explanation">
      <h2 class="important">2048 크리스마스 컵케이크 플레이 방법:</h2>
      <p><strong>방향키</strong>로 컵케이크를 밉니다. 같은 디자인이 닿으면 <strong>합쳐져</strong> 더 큰 디저트가 됩니다. <strong>2048 타일</strong>까지 이어가세요.</p>
      <p>크리스마스 테마의 클래식 2048 — 연말에 즐기기 좋습니다.</p>
    </article>""",
}

_CUPCAKES_FOOTER = {
    "pt": """<p class="description">
        <strong>2048 Cupcakes de Natal</strong> traz o clássico 2048 com cupcakes festivos. Junte peças até 2048 e além — grátis no navegador, sem download.
        <em>Jogue direto aqui no 2048 Hub!</em>
      </p>
      <p class="description">
        Para quem curte quebra-cabeça ou clima de fim de ano: desafie a família com a pontuação.
      </p>""",
    "de": """<p class="description">
        <strong>2048 Cupcakes Weihnachten</strong> ist das klassische 2048 mit festlichen Cupcakes. Verbinde bis 2048 und weiter — kostenlos im Browser, ohne Download.
        <em>Direkt auf 2048 Hub spielen!</em>
      </p>
      <p class="description">
        Für Rätselfans und Feiertagsstimmung: teile deinen Highscore mit Freunden.
      </p>""",
    "tr": """<p class="description">
        <strong>2048 Cupcakes Noel</strong>, klasik 2048'i noel cupcake'leriyle sunar. 2048'e ve ötesine birleş — tarayıcıda ücretsiz, indirme yok.
        <em>2048 Hub'da hemen oyna!</em>
      </p>
      <p class="description">
        Bulmaca sevenler ve bayram havası için: skorunu paylaş.
      </p>""",
    "ko": """<p class="description">
        <strong>2048 크리스마스 컵케이크</strong>는 클래식 2048에 크리스마스 컵케이크 테마를 더했습니다. 2048까지 합치세요 — 브라우저에서 무료, 설치 없음.
        <em>2048 Hub에서 바로 플레이!</em>
      </p>
      <p class="description">
        퍼즐을 좋아하거나 연말 분위기를 원한다면 점수에 도전해 보세요.
      </p>""",
}

_FLOWER_PANEL = {
    "pt": """<aside class="panel panel-right">
        <h2 class="panel-heading">Como jogar</h2>
        <ul class="how-list">
          <li>Setas ou deslize para mover as peças.</li>
          <li>Junte estágios iguais — semente, broto, flor.</li>
          <li>Em <strong>32+</strong>, uma flor abre com uma mensagem suave.</li>
          <li>Ganhe <strong>gotas de desejo</strong>; toque numa e depois numa peça para plantar.</li>
        </ul>
        <div class="stage-legend">
          <p class="legend-title">Estágios</p>
          <div class="legend-row"><span>🌱</span> Semente <em>2</em></div>
          <div class="legend-row"><span>🌿</span> Broto <em>4</em></div>
          <div class="legend-row"><span>🌷</span> Botão <em>8</em></div>
          <div class="legend-row"><span>🌸</span> Abrindo <em>16</em></div>
          <div class="legend-row"><span>🌼</span> Primeira flor <em>32</em></div>
          <div class="legend-row"><span>☀️</span> Flor desejo <em>2048</em></div>
        </div>
      </aside>""",
    "de": """<aside class="panel panel-right">
        <h2 class="panel-heading">Anleitung</h2>
        <ul class="how-list">
          <li>Pfeiltasten oder Wischen zum Schieben.</li>
          <li>Gleiche Stufen verbinden — Samen bis Blüte.</li>
          <li>Ab <strong>32</strong> öffnet sich eine Blüte mit kurzer Nachricht.</li>
          <li><strong>Wunschtropfen</strong> sammeln; Tropfen und Feld antippen, um zu pflanzen.</li>
        </ul>
        <div class="stage-legend">
          <p class="legend-title">Wachstumsstufen</p>
          <div class="legend-row"><span>🌱</span> Samen <em>2</em></div>
          <div class="legend-row"><span>🌿</span> Spross <em>4</em></div>
          <div class="legend-row"><span>🌷</span> Knospe <em>8</em></div>
          <div class="legend-row"><span>🌸</span> Aufgehend <em>16</em></div>
          <div class="legend-row"><span>🌼</span> Erste Blüte <em>32</em></div>
          <div class="legend-row"><span>☀️</span> Wunschblüte <em>2048</em></div>
        </div>
      </aside>""",
    "tr": """<aside class="panel panel-right">
        <h2 class="panel-heading">Nasıl oynanır</h2>
        <ul class="how-list">
          <li>Ok tuşları veya kaydırma ile taşları hareket ettir.</li>
          <li>Aynı aşamaları birleştir — tohumdan çiçeğe.</li>
          <li><strong>32+</strong> olunca bir çiçek kısa bir mesajla açılır.</li>
          <li><strong>dilek damlaları</strong> kazan; damlaya, sonra taşa dokunup tohum ek.</li>
        </ul>
        <div class="stage-legend">
          <p class="legend-title">Büyüme aşamaları</p>
          <div class="legend-row"><span>🌱</span> Tohum <em>2</em></div>
          <div class="legend-row"><span>🌿</span> Filiz <em>4</em></div>
          <div class="legend-row"><span>🌷</span> Tomurcuk <em>8</em></div>
          <div class="legend-row"><span>🌸</span> Açılış <em>16</em></div>
          <div class="legend-row"><span>🌼</span> İlk çiçek <em>32</em></div>
          <div class="legend-row"><span>☀️</span> Dilek çiçeği <em>2048</em></div>
        </div>
      </aside>""",
    "ko": """<aside class="panel panel-right">
        <h2 class="panel-heading">플레이 방법</h2>
        <ul class="how-list">
          <li>방향키나 스와이프로 타일을 밉니다.</li>
          <li>같은 단계를 합칩니다 — 씨앗에서 꽃까지.</li>
          <li><strong>32+</strong>에서 꽃이 열리며 짧은 메시지가 나옵니다.</li>
          <li><strong>소원 방울</strong>을 모아 방울과 타일을 눌러 씨앗을 심습니다.</li>
        </ul>
        <div class="stage-legend">
          <p class="legend-title">성장 단계</p>
          <div class="legend-row"><span>🌱</span> 씨앗 <em>2</em></div>
          <div class="legend-row"><span>🌿</span> 새싹 <em>4</em></div>
          <div class="legend-row"><span>🌷</span> 봉오리 <em>8</em></div>
          <div class="legend-row"><span>🌸</span> 피어남 <em>16</em></div>
          <div class="legend-row"><span>🌼</span> 첫 꽃 <em>32</em></div>
          <div class="legend-row"><span>☀️</span> 소원 꽃 <em>2048</em></div>
        </div>
      </aside>""",
}

_BYD_STORY = {
    "pt": """<section class="u9x-story" aria-labelledby="u9x-story-heading">
      <h2 id="u9x-story-heading">Yangwang U9X — o recorde por trás da peça máxima</h2>
      <p>
        Em <strong>1º de novembro de 2026</strong>, em Abu Dhabi, a Yangwang levou o <strong>U9 Xtreme (U9X)</strong> a
        <strong>503,17 km/h</strong> — o primeiro carro de série reconhecido acima de <strong>500 km/h</strong> em corrida única. A <strong>FIA</strong> e o Guinness registraram o feito.
      </p>
      <h3>Como isso aparece no 2048 BYD Cars</h3>
      <p>
        Você começa com modelos BYD do dia a dia e funde até <strong>Yangwang U9</strong> e a peça final <strong>U9X</strong>.
        Mesmos controles do 2048: setas (ou deslize); peças iguais viram o próximo carro.
      </p>
      <h3>Por que jogar aqui</h3>
      <p>
        Sem anúncios, sem download — só a escada BYD até o hipercarro do recorde. Veja até onde passa do 2048.
      </p>
    </section>""",
    "de": """<section class="u9x-story" aria-labelledby="u9x-story-heading">
      <h2 id="u9x-story-heading">Yangwang U9X — der Rekord hinter dem Top-Stein</h2>
      <p>
        Am <strong>1. November 2026</strong> in Abu Dhabi brachte Yangwang den <strong>U9 Xtreme (U9X)</strong> auf
        <strong>503,17 km/h</strong> — erster Serienwagen über <strong>500 km/h</strong> in Einzelfahrt, von der <strong>FIA</strong> anerkannt.
      </p>
      <h3>So taucht das im 2048 BYD Cars auf</h3>
      <p>
        Du startest mit Alltags-BYD-Modellen und verschmelzt bis <strong>Yangwang U9</strong> und den <strong>U9X</strong>-Stein.
        Klassische 2048-Steuerung: Pfeile oder Wischen; gleiche Steine werden zum nächsten Auto.
      </p>
      <h3>Warum hier spielen</h3>
      <p>
        Keine Werbung, kein Download — nur die BYD-Leiter bis zum Rekord-Hypercar. Wie weit kommst du über 2048 hinaus?
      </p>
    </section>""",
    "tr": """<section class="u9x-story" aria-labelledby="u9x-story-heading">
      <h2 id="u9x-story-heading">Yangwang U9X — en üst taştaki rekor</h2>
      <p>
        <strong>1 Kasım 2026</strong>'da Abu Dabi'de Yangwang, <strong>U9 Xtreme (U9X)</strong> ile
        <strong>503,17 km/s</strong> yaptı — tek yönde <strong>500 km/s</strong> üzeri tanınan ilk seri üretim. <strong>FIA</strong> sonucu onayladı.
      </p>
      <h3>2048 BYD Cars'ta hikâye</h3>
      <p>
        Günlük BYD modelleriyle başla, <strong>Yangwang U9</strong> ve <strong>U9X</strong> taşına kadar birleştir.
        Klasik 2048 kontrolleri: oklar veya kaydırma; eşler bir üst arabaya terfi eder.
      </p>
      <h3>Neden burada</h3>
      <p>
        Reklamsız, indirmesiz — rekor hiperarabaya uzanan BYD merdiveni. 2048'den ne kadar ileri gidebilirsin?
      </p>
    </section>""",
    "ko": """<section class="u9x-story" aria-labelledby="u9x-story-heading">
      <h2 id="u9x-story-heading">Yangwang U9X — 최고 타일 뒤의 기록</h2>
      <p>
        <strong>2026년 11월 1일</strong> 아부다비에서 Yangwang <strong>U9 Xtreme(U9X)</strong>가
        <strong>503.17 km/h</strong>를 기록했습니다. 단방향 <strong>500 km/h</strong>를 넘긴 최초의 양산차로 <strong>FIA</strong>가 인정했습니다.
      </p>
      <h3>2048 BYD Cars에 어떻게 반영되나요</h3>
      <p>
        일상적인 BYD 모델부터 합쳐 <strong>Yangwang U9</strong>와 최종 <strong>U9X</strong> 타일까지 올라갑니다.
        클래식 2048 조작: 방향키·스와이프, 같은 타일이 다음 차로 승격합니다.
      </p>
      <h3>여기서 하는 이유</h3>
      <p>
        광고·설치 없이 기록의 하이퍼카까지 이어지는 BYD 사다리. 2048 이후 어디까지 갈 수 있는지 도전해 보세요.
      </p>
    </section>""",
}

_BYD_FOOTER = {
    "pt": """<p class="description">
        <strong>2048 BYD Cars</strong> — 2048 grátis com peças BYD, do Seagull ao
        <strong>Yangwang U9X</strong>, inspirado no recorde de <strong>503,17 km/h</strong>.
        Sem anúncios. Jogue no 2048 Hub.
      </p>""",
    "de": """<p class="description">
        <strong>2048 BYD Cars</strong> — kostenloses 2048 mit BYD-Steinen von Seagull bis
        <strong>Yangwang U9X</strong>, inspiriert vom <strong>503,17 km/h</strong>-Rekord.
        Werbefrei auf 2048 Hub.
      </p>""",
    "tr": """<p class="description">
        <strong>2048 BYD Cars</strong> — Seagull'dan <strong>Yangwang U9X</strong>'e BYD taşlarıyla ücretsiz 2048,
        <strong>503,17 km/s</strong> rekorundan esinlenmiştir. Reklamsız, 2048 Hub'da.
      </p>""",
    "ko": """<p class="description">
        <strong>2048 BYD Cars</strong> — Seagull부터 <strong>Yangwang U9X</strong>까지 BYD 타일의 무료 2048,
        <strong>503.17 km/h</strong> 기록에서 영감을 받았습니다. 광고 없이 2048 Hub에서.
      </p>""",
}

_BYD_ABOUT = {
    "pt": (
        "2048 BYD Cars no 2048 Hub",
        "Junte modelos BYD do Seagull até o Yangwang U9X. Quebra-cabeça grátis inspirado no recorde de 503,17 km/h.",
        "O que é 2048 BYD Cars?",
        "Um 2048 temático BYD: carros iguais sobem na escada até o Yangwang U9X.",
        "O 2048 BYD Cars é grátis?",
        "Sim. Jogue no navegador no 2048 Hub, sem anúncios.",
    ),
    "de": (
        "2048 BYD Cars auf 2048 Hub",
        "BYD-Steine von Seagull bis Yangwang U9X verbinden. Kostenloses Rätsel zum 503,17-km/h-Rekord.",
        "Was ist 2048 BYD Cars?",
        "2048 mit BYD-Thema: gleiche Autos steigen die Leiter bis Yangwang U9X hoch.",
        "Ist 2048 BYD Cars kostenlos?",
        "Ja. Im Browser auf 2048 Hub spielen, ohne Werbung.",
    ),
    "tr": (
        "2048 Hub'da 2048 BYD Cars",
        "Seagull'dan Yangwang U9X'e BYD taşlarını birleştir. 503,17 km/s rekorundan esinlenen ücretsiz bulmaca.",
        "2048 BYD Cars nedir?",
        "BYD temalı 2048: eş araba taşları Yangwang U9X'e kadar terfi eder.",
        "2048 BYD Cars ücretsiz mi?",
        "Evet. 2048 Hub'da tarayıcıda, reklamsız.",
    ),
    "ko": (
        "2048 Hub의 2048 BYD Cars",
        "Seagull부터 Yangwang U9X까지 BYD 타일을 합칩니다. 503.17 km/h 기록에서 영감을 받은 무료 퍼즐입니다.",
        "2048 BYD Cars란?",
        "BYD 테마 2048: 같은 차 타일이 Yangwang U9X까지 승격합니다.",
        "2048 BYD Cars는 무료인가요?",
        "예. 2048 Hub에서 브라우저로 광고 없이 플레이합니다.",
    ),
}

_DOGE_HEAD = {
    "pt": (
        "Guia de pontuação Doge 2048",
        "Junte Doges iguais para desbloquear peças maiores. Cada Doge tem personalidade e valor.",
        "Como jogar Doge 2048 online",
        "Doge 2048 é um puzzle grátis no navegador: 2048 com memes Doge. Use setas, WASD ou deslize no celular. Duas peças iguais viram uma com o dobro do valor. Meta: a peça 2048 com o Shake Doge!",
        "Dicas de estratégia",
        "Quer pontuar mais? Tente isto:",
        "<li><strong>Canto:</strong> mantenha as maiores peças num canto</li><li><strong>Bordas:</strong> use as bordas para organizar</li><li><strong>Planeje:</strong> pense um passo à frente</li><li><strong>Ordem:</strong> suba os valores com calma</li>",
    ),
    "de": (
        "Doge-2048-Punkteguide",
        "Verbinde gleiche Doges für höhere Steine. Jeder Doge hat eigenen Charme und Wert.",
        "Doge 2048 online spielen",
        "Doge 2048 ist ein kostenloses Browser-Puzzle: 2048 mit Doge-Memes. Pfeiltasten, WASD oder Wischen. Gleiche Zahlen verschmelzen und verdoppeln sich. Ziel: der 2048-Stein mit Shake Doge!",
        "Strategietipps",
        "Für hohe Scores:",
        "<li><strong>Ecke:</strong> höchste Steine in einer Ecke halten</li><li><strong>Kanten:</strong> Ränder zum Sortieren nutzen</li><li><strong>Vorausplanen:</strong> nicht das Feld füllen</li><li><strong>Reihenfolge:</strong> Werte systematisch steigern</li>",
    ),
    "tr": (
        "Doge 2048 puan rehberi",
        "Aynı Doge'ları birleştir, daha yüksek taşları aç. Her Doge'nin kendine özgü puanı var.",
        "Doge 2048 çevrimiçi nasıl oynanır",
        "Doge 2048, Doge memeli ücretsiz tarayıcı bulmacasıdır. Ok, WASD veya kaydırma. Aynı sayılar birleşince değer iki kat olur. Hedef: Shake Doge'lu 2048 taşı!",
        "Strateji ipuçları",
        "Yüksek skor için:",
        "<li><strong>Köşe:</strong> en yüksek taşları köşede tut</li><li><strong>Kenarlar:</strong> tahtayı düzenlemek için kullan</li><li><strong>Plan:</strong> bir hamle önceden düşün</li><li><strong>Sıra:</strong> değerleri düzenli yükselt</li>",
    ),
    "ko": (
        "도지 2048 점수 안내",
        "같은 도지를 합쳐 더 높은 타일을 잠금 해제하세요. 도마다 점수가 다릅니다.",
        "도지 2048 온라인 플레이 방법",
        "도지 2048은 도지 밈과 2048을 합친 무료 브라우저 퍼즐입니다. 방향키, WASD, 모바일 스와이프. 같은 숫자가 닿으면 두 배가 됩니다. 목표는 쉐이크 도지 2048 타일!",
        "전략 팁",
        "고득점을 위해:",
        "<li><strong>모서리:</strong> 큰 타일을 한 모서리에 고정</li><li><strong>가장자리:</strong> 정리에 활용</li><li><strong>미리 보기:</strong> 한 수 앞을 생각</li><li><strong>순서:</strong> 값을 차례로 키우기</li>",
    ),
}

_PACMAN = {
    "pt": "WASD ou setas para mover no labirinto 3D.",
    "de": "WASD oder Pfeiltasten bewegen dich im 3D-Labyrinth.",
    "tr": "3D labirentte WASD veya ok tuşları.",
    "ko": "WASD 또는 방향키로 3D 미로를 이동합니다.",
}

_PACMAN_DETAIL = {
    "pt": "WASD ou setas: W/↑ e S/↓ ileri-geri; A/← ve D/→ sol-sağ döner.",
    "de": "WASD oder Pfeile: W/↑ und S/↓ vor/zurück; A/← und D/→ drehen links/rechts.",
    "tr": "WASD veya oklar: W/↑ ve S/↓ ileri-geri; A/← ve D/→ ile dön.",
    "ko": "WASD 또는 방향키: W/↑·S/↓ 전진·후진, A/←·D/→ 좌우 회전.",
}


def apply_wave2_game_shell(html: str, locale: str, slug: str) -> str:
    if locale not in LOCALES:
        return html

    if slug == "2048cupcakes-christmas":
        html = re.sub(
            r"<article class=\"game-explanation\">.*?</article>",
            _CUPCAKES_XMAS[locale],
            html,
            count=1,
            flags=re.DOTALL,
        )
        html = re.sub(
            r"(<footer class=\"footer\">\s*)<p class=\"description\">\s*<strong>2048 Cupcakes Christmas</strong>.*?"
            r"</p>\s*<p class=\"description\">\s*Whether you.*?</p>",
            r"\1" + _CUPCAKES_FOOTER[locale],
            html,
            count=1,
            flags=re.DOTALL,
        )

    if slug == "flower-field":
        html = re.sub(
            r'<aside class="panel panel-right">.*?</aside>',
            _FLOWER_PANEL[locale],
            html,
            count=1,
            flags=re.DOTALL,
        )

    if slug == "byd-cars":
        html = re.sub(
            r'<section class="u9x-story" aria-labelledby="u9x-story-heading">.*?</section>',
            _BYD_STORY[locale],
            html,
            count=1,
            flags=re.DOTALL,
        )
        html = re.sub(
            r'<p class="description">\s*<strong>2048 BYD Cars</strong> — free online.*?</p>',
            _BYD_FOOTER[locale],
            html,
            count=1,
            flags=re.DOTALL,
        )
        h2, p, q1, a1, q2, a2 = _BYD_ABOUT[locale]
        html = html.replace("<h2 style=\"font-size:1.15rem;margin:0 0 8px;\">2048 BYD Cars on 2048 Hub</h2>", f'<h2 style="font-size:1.15rem;margin:0 0 8px;">{h2}</h2>')
        html = html.replace(
            "<p>2048 BYD Cars merges BYD model tiles from Seagull toward Yangwang U9X. Free, ad-free puzzle inspired by the 503.17 km/h record run.</p>",
            f"<p>{p}</p>",
        )
        html = html.replace("<h4 style=\"font-size:0.95rem;margin:12px 0 4px;\">What is 2048 BYD Cars?</h4>", f'<h4 style="font-size:0.95rem;margin:12px 0 4px;">{q1}</h4>')
        html = html.replace(
            "<p style=\"margin:0 0 8px;\">A BYD-themed 2048 game: matching car tiles promote up a model ladder ending at Yangwang U9X.</p>",
            f'<p style="margin:0 0 8px;">{a1}</p>',
        )
        html = html.replace("<h4 style=\"font-size:0.95rem;margin:12px 0 4px;\">Is 2048 BYD Cars free?</h4>", f'<h4 style="font-size:0.95rem;margin:12px 0 4px;">{q2}</h4>')
        html = html.replace("<p style=\"margin:0 0 8px;\">Yes. Play in the browser on 2048 Hub with no ads.</p>", f'<p style="margin:0 0 8px;">{a2}</p>')

    if slug == "doge-2048":
        sg, sp, h2, body, h3, _intro, tips = _DOGE_HEAD[locale]
        html = html.replace("<h2>Doge 2048 Scoring Guide</h2>", f"<h2>{sg}</h2>")
        html = html.replace(
            "<p>Combine similar Doges to unlock higher value tiles! Each Doge has a unique personality and score value.</p>",
            f"<p>{sp}</p>",
        )
        html = html.replace("<h2>How to Play Doge 2048 Online</h2>", f"<h2>{h2}</h2>")
        html = re.sub(
            r"<p>Doge 2048 is the ultimate free online puzzle game.*?</p>",
            f"<p>{body}</p>",
            html,
            count=1,
            flags=re.DOTALL,
        )
        html = html.replace("<h2>Best Doge 2048 Strategy Tips</h2>", f"<h2>{h3}</h2>")
        html = html.replace("<p>Master these proven strategies to achieve high scores in Doge 2048:</p>", f"<p>{_intro}</p>")
        html = re.sub(
            r"<ul>\s*<li><strong>Corner Strategy:</strong>.*?</ul>",
            f"<ul>{tips}</ul>",
            html,
            count=1,
            flags=re.DOTALL,
        )

    if slug == "pacman-3d":
        html = html.replace("WASD or arrow keys move through the 3D maze.", _PACMAN[locale])
        html = html.replace(
            "WASD or Arrow keys: W/↑ and S/↓ to move forward/backward; A/← and D/→ to turn left/right.",
            _PACMAN_DETAIL[locale],
        )

    home = f"{SITE}/{locale}/"
    html = html.replace(f'<a href="{SITE}/">← Home · 2048 Hub</a>', f'<a href="{home}">← {HUB_META[locale]["home"]} · 2048 Hub</a>')

    return html