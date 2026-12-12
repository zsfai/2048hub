#!/usr/bin/env python3
"""Localize Taylor Swift 2048 how-to / eras / footer body for all folder locales."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = "taylor-swift-2048"

# Compact but natural era blurbs; album names kept as proper nouns.
# Each locale: ui + eras list of {alt,h3,p}
LOCALES: dict[str, dict] = {}


def L(
    how_aria: str,
    how_h2: str,
    rules_label: str,
    rules_html: str,
    eras_label: str,
    eras_intro_html: str,
    eras_h2: str,
    show_more: str,
    hide_all: str,
    toggle_aria: str,
    footer_html: str,
    copyright_suffix: str,
    eras: list[tuple[str, str, str]],
) -> dict:
    return {
        "how_aria": how_aria,
        "how_h2": how_h2,
        "rules_label": rules_label,
        "rules_html": rules_html,
        "eras_label": eras_label,
        "eras_intro_html": eras_intro_html,
        "eras_h2": eras_h2,
        "show_more": show_more,
        "hide_all": hide_all,
        "toggle_aria": toggle_aria,
        "footer_html": footer_html,
        "copyright_suffix": copyright_suffix,
        "eras": eras,
    }


LOCALES["ja"] = L(
    "遊び方",
    "Taylor Swift 2048 の遊び方",
    "ルール：",
    "矢印キーでTaylor Swiftタイルを動かします。同じ時代の画像どうしが触れると<strong>1枚に合体</strong>します。アイコニックな2048タイルを目指して、ハイスコアに挑戦しましょう！",
    "収録されている時代：",
    "カントリー時代からポップの頂点まで、各タイルはTaylor Swiftのキャリアの時代を表します。すべて合体して伝説の2048タイルに到達できますか？",
    "Taylor Swift の時代",
    "もっと見る",
    "閉じる",
    "時代一覧の表示切替",
    "<strong>Taylor Swift 2048</strong> — クラシック2048にTaylor Swiftタイルをあしらった無料パズル。広告なし、ダウンロード不要。",
    "無断転載を禁じます。",
    [
        ("カーリーヘアの若いTaylor Swift（リトル・マーメイドのシャツ）", "Debut時代 — はじまり",
         "巻き髪とキラキラした瞳の若いTaylor。『リトル・マーメイド』のシャツ姿は、純度の高いカントリーサウンドで世界を魅了する旅の始まりを写しています。"),
        ("Fearless時代のTaylor Swift（長い巻き髪と青い瞳）", "Fearless時代 — 輝くスターダム",
         "金色の巻き髪と青い瞳が印象的なFearless時代。グラミー受賞期のロマンチックな物語性と、蝶や緑に囲まれた夢見るような自信が詰まった一枚です。"),
        ("セピア調のSpeak Nowポートレート（目を閉じたTaylor）", "Speak Now時代 — 幻想的な夢",
         "風になびく髪と閉じた瞳のセピア写真。Speak Now期の内省と物語性が、ソングライターとしての声を確立した転換点を静かに語ります。"),
        ("紫のチュールドレスのSpeak Nowジャケット", "Speak Now時代 — パープル・ドリームス",
         "肩越しに見つめる自信と神秘。紫のチュールとドラマチックな光が、ロマンチックな語りと自己表現が交差する象徴的なジャケットです。"),
        ("ビンテージカーとオレンジの帽子のRed時代", "Red時代 — 秋のメランコリー",
         "コンバーチブルに座るTaylor。ベルベットの帽子と赤いリップ、秋の景色が、より大人びた複雑な物語へと進んだRed期の情感を映します。"),
        ("風になびく髪とカモメの1989ジャケット", "1989時代 — ポップの完成形",
         "赤いリップと晴れ渡る空、カモメ。自由で明るいポップ美学が、Taylorがポップスーパースターへと完全に変貌した1989期を象徴します。"),
        ("新聞切り抜きの白黒Reputationジャケット", "Reputation時代 — ダークな再生",
         "左右で対照的な白黒ポートレート。メディアへの応答と、よりダークで強いペルソナへの再発明を一枚に凝縮したReputation期です。"),
        ("パステル調のLover時代ポートレート", "Lover時代 — パステルの夢",
         "淡い色と柔らかい光。愛・幸福・自己受容をテーマにしたLover期の、ロマンチックで夢幻的な雰囲気を捉えています。"),
        ("霧の森に立つfolklore/evermoreのTaylor", "folklore/evermore時代 — 魔法の森",
         "白黒の霧深い森。インディーフォークの語り口と、忘れられた物語へ誘う静かなまなざしが、両アルバムの世界観を体現します。"),
        ("長い三つ編みとチェックのコート（evermore）", "evermore時代 — 冬の静寂",
         "後ろ姿の長い三つ編みとアーストーンのチェックコート。冬の木立と曇り空が、folkloreの姉妹作らしい内省的な空気を作ります。"),
        ("青いアイシャドウとマッチのMidnightsジャケット", "Midnights時代 — 内省の光",
         "青いアイシャドウと赤いリップ、灯したマッチの光。真夜中の思索と率直な作詞を象徴する、親密で印象的なジャケットです。"),
        ("ベッドに横たわるTTPDジャケット", "The Tortured Poets Department時代 — 繊細な親密さ",
         "セピア調で目を閉じ横たわる姿。生々しい感情と詩的な物語が交差する、きわめて個人的なアルバムのムードを静かに伝えています。"),
    ],
)

LOCALES["es"] = L(
    "Cómo jugar",
    "Cómo jugar a Taylor Swift 2048",
    "Reglas:",
    "Usa las <strong>flechas</strong> para mover las fichas de Taylor Swift. Cuando dos fichas con la misma era se tocan, ¡se <strong>fusionan en una</strong>! Combina hasta la ficha 2048 icónica y busca la mejor puntuación.",
    "Eras incluidas:",
    "Desde sus inicios country hasta el pop, cada ficha representa una era de su carrera. ¿Puedes llegar a la legendaria ficha 2048?",
    "Eras de Taylor Swift",
    "Ver más eras",
    "Ocultar eras",
    "Mostrar u ocultar eras",
    "<strong>Taylor Swift 2048</strong> — el clásico 2048 con fichas de Taylor Swift. Gratis, sin anuncios ni descarga.",
    "Todos los derechos reservados.",
    [
        ("Taylor joven con pelo rizado y camiseta de La Sirenita", "Era Debut — El comienzo",
         "La joven Taylor, con rizos y mirada curiosa, con su camiseta de La Sirenita: el inicio del country auténtico que conquistaría el mundo."),
        ("Taylor en la era Fearless con rizos dorados", "Era Fearless — Estrellato encantador",
         "Cascada de rizos dorados y ojos azules frente a mariposas y follaje: sueños juveniles y relatos románticos del periodo ganador de Grammys."),
        ("Retrato sepia de Speak Now con ojos cerrados", "Era Speak Now — Sueños etéreos",
         "Cabello al viento y ojos cerrados en sepia: la profundidad emocional y el dominio narrativo con el que Taylor afirmó su voz de compositora."),
        ("Portada Speak Now con tul morado", "Era Speak Now — Sueños en púrpura",
         "Mirada por encima del hombro entre tul morado: mezcla de romanticismo y autoexpresión que define esta portada icónica."),
        ("Era Red en coche vintage con boina naranja", "Era Red — Melancolía otoñal",
         "En un descapotable, boina de terciopelo y labios rojos: la madurez emocional de Red frente a un otoño desnudo."),
        ("Portada 1989 con labios rojos y gaviotas", "Era 1989 — Pop perfecto",
         "Cabello al viento, labios rojos y cielo azul con gaviotas: la libertad pop que selló su transformación en superestrella."),
        ("Portada Reputation en blanco y negro", "Era Reputation — Renacer oscuro",
         "Retrato partido en B/N entre vulnerabilidad y desafío mediático: la reinvención oscura y confiada de Reputation."),
        ("Retrato pastel de la era Lover", "Era Lover — Sueños pastel",
         "Colores pastel y luz suave: amor, felicidad y autoaceptación en la etapa más romántica y soñadora."),
        ("Taylor en un bosque brumoso folklore/evermore", "Era folklore/evermore — Bosque encantado",
         "Bosque brumoso en B/N y abrigo oscuro: la narración indie-folk y los secretos susurrados de estos discos aclamados."),
        ("Trenza larga y abrigo de cuadros evermore", "Era evermore — Soledad invernal",
         "Trenza hasta la cintura y abrigo a cuadros en un bosque invernal: la melancolía contemplativa hermana de folklore."),
        ("Portada Midnights con sombra azul y cerilla", "Era Midnights — Brillo introspectivo",
         "Sombra azul, labios rojos y una cerilla encendida: pensamientos de madrugada y honestidad cruda de Midnights."),
        ("Portada TTPD tumbada en la cama", "Era The Tortured Poets Department — Intimidad vulnerable",
         "Sepia, ojos cerrados sobre la cama: la honestidad emocional y la poesía íntima de este álbum tan personal."),
    ],
)

LOCALES["fr"] = L(
    "Comment jouer",
    "Comment jouer à Taylor Swift 2048",
    "Règles :",
    "Utilisez les <strong>flèches</strong> pour déplacer les tuiles Taylor Swift. Quand deux tuiles de la même ère se touchent, elles <strong>fusionnent</strong> ! Visez la tuile 2048 iconique et le meilleur score.",
    "Ères présentes :",
    "Du country aux sommets pop, chaque tuile représente une ère de sa carrière. Pouvez-vous atteindre la légendaire tuile 2048 ?",
    "Les ères de Taylor Swift",
    "Voir plus d'ères",
    "Masquer les ères",
    "Afficher ou masquer les ères",
    "<strong>Taylor Swift 2048</strong> — le 2048 classique avec des tuiles Taylor Swift. Gratuit, sans pubs ni téléchargement.",
    "Tous droits réservés.",
    [
        ("Jeune Taylor aux cheveux bouclés et t-shirt La Petite Sirène", "Ère Debut — Le commencement",
         "Jeune Taylor aux boucles et au regard émerveillé, en t-shirt La Petite Sirène : le départ du country authentique qui allait conquérir le monde."),
        ("Taylor Fearless aux longs cheveux bouclés", "Ère Fearless — Stardom enchanté",
         "Cascade de boucles dorées et yeux bleus parmi papillons et feuillage : rêves de jeunesse et récits romantiques de la période Grammy."),
        ("Portrait sépia Speak Now les yeux fermés", "Ère Speak Now — Rêves éthérés",
         "Cheveux au vent et yeux fermés en sépia : profondeur émotionnelle et maîtrise narrative où Taylor affirme sa voix d'autrice."),
        ("Pochette Speak Now en tulle violet", "Ère Speak Now — Rêves violets",
         "Regard par-dessus l'épaule dans le tulle violet : romantisme et affirmation de soi sur cette pochette iconique."),
        ("Ère Red en voiture vintage et casquette orange", "Ère Red — Mélancolie d'automne",
         "Dans un cabriolet, casquette en velours et rouge à lèvres : la maturité émotionnelle de Red face à un automne dépouillé."),
        ("Pochette 1989, rouge à lèvres et mouettes", "Ère 1989 — Pop parfait",
         "Cheveux au vent, lèvres rouges et ciel bleu aux mouettes : la liberté pop de sa métamorphose en superstar."),
        ("Pochette Reputation en noir et blanc", "Ère Reputation — Renaissance sombre",
         "Portrait scindé N&B entre vulnérabilité et défi médiatique : la réinvention sombre et affirmée de Reputation."),
        ("Portrait pastel de l'ère Lover", "Ère Lover — Rêves pastel",
         "Pastels et lumière douce : amour, bonheur et acceptation de soi dans l'ère la plus romanesque."),
        ("Taylor dans une forêt brumeuse folklore/evermore", "Ère folklore/evermore — Bois enchantés",
         "Forêt brumeuse en N&B et long manteau : narration indie-folk et secrets murmurés de ces albums acclamés."),
        ("Longue tresse et manteau à carreaux evermore", "Ère evermore — Solitude d'hiver",
         "Longue tresse et manteau à carreaux dans une forêt d'hiver : la mélancolie contemplative sœur de folklore."),
        ("Pochette Midnights, ombre bleue et allumette", "Ère Midnights — Lueur introspective",
         "Ombre bleue, lèvres rouges et allumette : pensées de minuit et honnêteté brute de Midnights."),
        ("Pochette TTPD allongée sur le lit", "Ère The Tortured Poets Department — Intimité vulnérable",
         "Sépia, yeux fermés sur le lit : l'honnêteté émotionnelle et la poésie intime de cet album très personnel."),
    ],
)

LOCALES["it"] = L(
    "Come si gioca",
    "Come giocare a Taylor Swift 2048",
    "Regole:",
    "Usa le <strong>frecce</strong> per muovere le tessere Taylor Swift. Quando due tessere della stessa era si toccano, <strong>si fondono in una</strong>! Combina fino alla tessera 2048 iconica e punta al punteggio più alto.",
    "Ere presenti:",
    "Dagli inizi country al pop, ogni tessera rappresenta un'era della carriera. Riesci a raggiungere la leggendaria tessera 2048?",
    "Le ere di Taylor Swift",
    "Mostra altre ere",
    "Nascondi le ere",
    "Mostra o nascondi le ere",
    "<strong>Taylor Swift 2048</strong> — il classico 2048 con tessere Taylor Swift. Gratis, senza annunci né download.",
    "Tutti i diritti riservati.",
    [
        ("Taylor giovane con ricci e maglietta La Sirenetta", "Era Debut — L'inizio",
         "La giovane Taylor dai ricci e dallo sguardo meravigliato, con la maglietta de La Sirenetta: l'inizio del country autentico che avrebbe conquistato il mondo."),
        ("Taylor Fearless con lunghi ricci biondi", "Era Fearless — Stardom incantevole",
         "Cascata di ricci dorati e occhi blu tra farfalle e fogliame: sogni giovanili e racconti romantici del periodo da Grammy."),
        ("Ritratto seppia Speak Now a occhi chiusi", "Era Speak Now — Sogni eterei",
         "Capelli al vento e occhi chiusi in seppia: profondità emotiva e maestria narrativa con cui Taylor afferma la sua voce di autrice."),
        ("Cover Speak Now con tulle viola", "Era Speak Now — Sogni viola",
         "Sguardo oltre la spalla nel tulle viola: romanticismo e autoespressione in questa cover iconica."),
        ("Era Red in auto d'epoca con berretto arancio", "Era Red — Malinconia d'autunno",
         "In una cabrio, berretto di velluto e rossetto rosso: la maturità emotiva di Red sullo sfondo di un autunno spoglio."),
        ("Cover 1989 con rossetto e gabbiani", "Era 1989 — Pop perfetto",
         "Capelli al vento, labbra rosse e cielo con gabbiani: la libertà pop della trasformazione in superstar."),
        ("Cover Reputation in bianco e nero", "Era Reputation — Rinascita oscura",
         "Ritratto spezzato in B/N tra vulnerabilità e sfida mediatica: la reinvenzione oscura e sicura di Reputation."),
        ("Ritratto pastello dell'era Lover", "Era Lover — Sogni pastello",
         "Pastelli e luce soffusa: amore, felicità e accettazione di sé nell'era più romantica."),
        ("Taylor in una foresta nebbiosa folklore/evermore", "Era folklore/evermore — Bosco incantato",
         "Foresta nebbiosa in B/N e cappotto scuro: narrazione indie-folk e segreti sussurrati di questi album acclamati."),
        ("Lunga treccia e cappotto a quadri evermore", "Era evermore — Solitudine invernale",
         "Lunga treccia e cappotto a quadri in una foresta invernale: la malinconia contemplativa sorella di folklore."),
        ("Cover Midnights con ombretto blu e fiammifero", "Era Midnights — Bagliore introspettivo",
         "Ombretto blu, labbra rosse e fiammifero acceso: pensieri di mezzanotte e onestà cruda di Midnights."),
        ("Cover TTPD sdraiata sul letto", "Era The Tortured Poets Department — Intimità vulnerabile",
         "Seppia, occhi chiusi sul letto: onestà emotiva e poesia intima di questo album profondamente personale."),
    ],
)

LOCALES["pt"] = L(
    "Como jogar",
    "Como jogar Taylor Swift 2048",
    "Regras:",
    "Use as <strong>setas</strong> para mover as peças de Taylor Swift. Quando duas peças da mesma era se tocam, elas <strong>se fundem em uma</strong>! Combine até a peça 2048 icônica e busque a maior pontuação.",
    "Eras incluídas:",
    "Do country ao auge do pop, cada peça representa uma era da carreira. Você consegue chegar à lendária peça 2048?",
    "Eras de Taylor Swift",
    "Ver mais eras",
    "Ocultar eras",
    "Mostrar ou ocultar eras",
    "<strong>Taylor Swift 2048</strong> — o 2048 clássico com peças de Taylor Swift. Grátis, sem anúncios nem download.",
    "Todos os direitos reservados.",
    [
        ("Taylor jovem de cabelo cacheado e camiseta A Pequena Sereia", "Era Debut — O começo",
         "A jovem Taylor de cachos e olhar curioso, com a camiseta de A Pequena Sereia: o início do country autêntico que conquistaria o mundo."),
        ("Taylor Fearless com longos cachos dourados", "Era Fearless — Estrelato encantador",
         "Cachos dourados e olhos azuis entre borboletas e folhagem: sonhos juvenis e histórias românticas do período vencedor do Grammy."),
        ("Retrato sépia Speak Now de olhos fechados", "Era Speak Now — Sonhos etéreos",
         "Cabelo ao vento e olhos fechados em sépia: profundidade emocional e domínio narrativo em que Taylor afirma sua voz de compositora."),
        ("Capa Speak Now com tule roxo", "Era Speak Now — Sonhos em roxo",
         "Olhar por cima do ombro no tule roxo: romantismo e autoexpressão nesta capa icônica."),
        ("Era Red em carro vintage com boina laranja", "Era Red — Melancolia de outono",
         "Num conversível, boina de veludo e batom vermelho: a maturidade emocional de Red diante de um outono desfolhado."),
        ("Capa 1989 com batom vermelho e gaivotas", "Era 1989 — Pop perfeito",
         "Cabelo ao vento, lábios vermelhos e céu com gaivotas: a liberdade pop da transformação em superestrela."),
        ("Capa Reputation em preto e branco", "Era Reputation — Renascimento sombrio",
         "Retrato partido em P&B entre vulnerabilidade e desafio midiático: a reinvenção sombria e confiante de Reputation."),
        ("Retrato pastel da era Lover", "Era Lover — Sonhos pastel",
         "Pastéis e luz suave: amor, felicidade e autoaceitação na fase mais romântica."),
        ("Taylor numa floresta enevoada folklore/evermore", "Era folklore/evermore — Bosque encantado",
         "Floresta enevoada em P&B e casaco escuro: narrativa indie-folk e segredos sussurrados destes álbuns aclamados."),
        ("Trança longa e casaco xadrez evermore", "Era evermore — Solidão de inverno",
         "Trança longa e casaco xadrez numa floresta de inverno: a melancolia contemplativa irmã de folklore."),
        ("Capa Midnights com sombra azul e fósforo", "Era Midnights — Brilho introspectivo",
         "Sombra azul, lábios vermelhos e fósforo aceso: pensamentos da madrugada e honestidade crua de Midnights."),
        ("Capa TTPD deitada na cama", "Era The Tortured Poets Department — Intimidade vulnerável",
         "Sépia, olhos fechados na cama: honestidade emocional e poesia íntima deste álbum tão pessoal."),
    ],
)

LOCALES["de"] = L(
    "So wird gespielt",
    "So spielst du Taylor Swift 2048",
    "Regeln:",
    "Bewege die Taylor-Swift-Kacheln mit den <strong>Pfeiltasten</strong>. Berühren sich zwei Kacheln derselben Ära, <strong>verschmelzen</strong> sie! Strebe die ikonische 2048-Kachel und den Highscore an.",
    "Enthaltene Ären:",
    "Vom Country-Anfang bis zum Pop-Höhepunkt steht jede Kachel für eine Karrierephase. Schaffst du die legendäre 2048-Kachel?",
    "Taylor-Swift-Ären",
    "Mehr Ären zeigen",
    "Ären ausblenden",
    "Ären ein- oder ausblenden",
    "<strong>Taylor Swift 2048</strong> — klassisches 2048 mit Taylor-Swift-Kacheln. Kostenlos, ohne Werbung und Download.",
    "Alle Rechte vorbehalten.",
    [
        ("Junge Taylor mit Locken und Arielle-Shirt", "Debut-Ära — Der Anfang",
         "Die junge Taylor mit Locken und großen Augen im Arielle-Shirt: der Start des authentischen Country-Sounds, der Herzen erobern sollte."),
        ("Taylor in der Fearless-Ära mit goldenen Locken", "Fearless-Ära — Bezaubernder Ruhm",
         "Goldene Locken und blaue Augen zwischen Schmetterlingen und Blattwerk: jugendliche Träume und romantisches Erzählen der Grammy-Zeit."),
        ("Sepia-Porträt Speak Now mit geschlossenen Augen", "Speak-Now-Ära — Ätherische Träume",
         "Windverwehtes Haar und geschlossene Augen in Sepia: emotionale Tiefe und Erzählkunst, mit der Taylor ihre Stimme als Songwriterin fand."),
        ("Speak-Now-Cover mit lila Tüll", "Speak-Now-Ära — Lila Träume",
         "Blick über die Schulter im lila Tüll: Romantik und Selbstausdruck auf diesem ikonischen Cover."),
        ("Red-Ära im Oldtimer mit oranger Mütze", "Red-Ära — Herbstmelancholie",
         "Im Cabrio mit Samtmütze und rotem Lippenstift: die emotionale Reife von Red vor kahlem Herbsthintergrund."),
        ("1989-Cover mit rotem Lippenstift und Möwen", "1989-Ära — Pop-Perfektion",
         "Windverwehtes Haar, rote Lippen und Möwen am blauen Himmel: die Pop-Freiheit ihrer Superstar-Verwandlung."),
        ("Reputation-Cover in Schwarzweiß", "Reputation-Ära — Dunkle Wiedergeburt",
         "Geteiltes S/W-Porträt zwischen Verletzlichkeit und medialem Trotz: die dunkle, selbstbewusste Neuerfindung von Reputation."),
        ("Pastellporträt der Lover-Ära", "Lover-Ära — Pastellträume",
         "Pastelltöne und weiches Licht: Liebe, Glück und Selbstannahme in der romantischsten Phase."),
        ("Taylor im nebligen folklore/evermore-Wald", "folklore/evermore-Ära — Verzauberter Wald",
         "Nebliger S/W-Wald und dunkler Mantel: indie-folkhafte Erzählungen und geflüsterte Geheimnisse dieser gefeierten Alben."),
        ("Langer Zopf und Karomantel evermore", "evermore-Ära — Winterliche Stille",
         "Langer Zopf und Karomantel im Winterwald: die kontemplative Melancholie als Schwester von folklore."),
        ("Midnights-Cover mit blauem Lidschatten und Streichholz", "Midnights-Ära — Introspektives Leuchten",
         "Blauer Lidschatten, rote Lippen und brennendes Streichholz: Mitternachtgedanken und rohe Ehrlichkeit von Midnights."),
        ("TTPD-Cover liegend im Bett", "The Tortured Poets Department-Ära — Verletzliche Nähe",
         "Sepia, geschlossene Augen im Bett: emotionale Ehrlichkeit und intime Poesie dieses sehr persönlichen Albums."),
    ],
)

LOCALES["tr"] = L(
    "Nasıl oynanır",
    "Taylor Swift 2048 nasıl oynanır",
    "Kurallar:",
    "Taylor Swift karolarını <strong>ok tuşlarıyla</strong> hareket ettirin. Aynı döneme ait iki karo birbirine değince <strong>birleşir</strong>! İkonik 2048 karosuna ve en yüksek skora ulaşın.",
    "Yer alan dönemler:",
    "Country başlangıcından pop zirvesine, her karo kariyerinin bir dönemini temsil eder. Efsanevi 2048 karosuna ulaşabilir misiniz?",
    "Taylor Swift dönemleri",
    "Daha fazla dönem",
    "Dönemleri gizle",
    "Dönemleri göster veya gizle",
    "<strong>Taylor Swift 2048</strong> — klasik 2048’in Taylor Swift karolu hali. Ücretsiz, reklamsız, indirmeden.",
    "Tüm hakları saklıdır.",
    [
        ("Kıvırcık saçlı genç Taylor, Küçük Denizkızı tişörtüyle", "Debut dönemi — Başlangıç",
         "Kıvırcık saçlı, meraklı bakışlı genç Taylor ve Küçük Denizkızı tişörtü: dünyayı fethedecek otantik country yolculuğunun başlangıcı."),
        ("Fearless dönemi altın kıvırcık saçlı Taylor", "Fearless dönemi — Büyüleyici yıldızlık",
         "Altın kıvırcıklar ve mavi gözler, kelebekler ve yeşillik arasında: Grammy döneminin gençlik hayalleri ve romantik anlatımı."),
        ("Gözleri kapalı Speak Now sepya portre", "Speak Now dönemi — Ethereal rüyalar",
         "Rüzgârda saçlar ve kapalı gözler: Taylor’ın söz yazarlığı sesini bulduğu duygusal derinlik ve anlatı ustalığı."),
        ("Mor tül elbiseli Speak Now kapağı", "Speak Now dönemi — Mor rüyalar",
         "Omzunun üzerinden bakış ve mor tül: romantizm ile öz ifadenin buluştuğu ikonik kapak."),
        ("Turuncu kasketli Red dönemi vintage araba", "Red dönemi — Sonbahar melankolisi",
         "Cabrio’da kadife kasket ve kırmızı ruj: Red’in olgun duygusal anlatımı, çıplak sonbahar manzarasıyla."),
        ("Kırmızı rujlu 1989 kapağı ve martılar", "1989 dönemi — Kusursuz pop",
         "Rüzgârda saçlar, kırmızı dudaklar ve martılı mavi gökyüzü: süperstar dönüşümünün özgür pop estetiği."),
        ("Siyah-beyaz Reputation kapağı", "Reputation dönemi — Karanlık yeniden doğuş",
         "Kırılganlık ile medya meydan okumasını yan yana getiren S/B portre: Reputation’ın karanlık, özgüvenli yenilenişi."),
        ("Pastel Lover dönemi portresi", "Lover dönemi — Pastel rüyalar",
         "Pastel renkler ve yumuşak ışık: aşk, mutluluk ve kendini kabulün en romantik dönemi."),
        ("Sisli ormanda folklore/evermore Taylor", "folklore/evermore dönemi — Büyülü orman",
         "Sisli S/B orman ve koyu kaban: bu övgü alan albümlerin indie-folk anlatısı ve fısıldanan sırları."),
        ("Uzun örgü ve ekose kaban evermore", "evermore dönemi — Kış yalnızlığı",
         "Beline kadar örgü ve ekose kaban, kış ormanında: folklore’un kardeşi olan düşünceli melankoli."),
        ("Mavi far ve kibritli Midnights kapağı", "Midnights dönemi — İçsel ışıltı",
         "Mavi far, kırmızı dudaklar ve yanan kibrit: gece yarısı düşünceleri ve Midnights’ın çiğ dürüstlüğü."),
        ("Yatakta uzanan TTPD kapağı", "The Tortured Poets Department dönemi — Kırılgan yakınlık",
         "Sepya, yatakta kapalı gözler: bu çok kişisel albümün duygusal dürüstlüğü ve içten şiiri."),
    ],
)

LOCALES["ko"] = L(
    "플레이 방법",
    "Taylor Swift 2048 플레이 방법",
    "규칙:",
    "<strong>방향키</strong>로 Taylor Swift 타일을 움직이세요. 같은 시대 이미지가 만나면 <strong>하나로 합쳐집니다</strong>! 상징적인 2048 타일과 최고 점수에 도전하세요.",
    "수록된 시대:",
    "컨트리 시작부터 팝 정점까지, 각 타일은 커리어의 한 시대를 나타냅니다. 전설의 2048 타일에 도달할 수 있을까요?",
    "Taylor Swift 시대",
    "시대 더 보기",
    "접기",
    "시대 목록 펼치기/접기",
    "<strong>Taylor Swift 2048</strong> — 클래식 2048에 Taylor Swift 타일을 입힌 무료 퍼즐. 광고 없음, 다운로드 불필요.",
    "모든 권리 보유.",
    [
        ("곱슬머리 어린 Taylor와 인어공주 티셔츠", "Debut 시대 — 시작",
         "곱슬머리와 호기심 가득한 눈빛의 어린 Taylor, 인어공주 티셔츠. 세계를 사로잡을 순수한 컨트리의 출발점입니다."),
        ("Fearless 시대의 긴 곱슬머리 Taylor", "Fearless 시대 — 매혹적인 스타덤",
         "금빛 곱슬과 파란 눈, 나비와 녹음 사이. 그래미 시기의 청춘 꿈과 로맨틱한 스토리텔링이 담긴 장면입니다."),
        ("눈을 감은 Speak Now 세피아 초상", "Speak Now 시대 — 몽환적 꿈",
         "바람에 날리는 머리와 감은 눈의 세피아 사진. 작곡가로서의 목소리를 확립한 감정의 깊이와 서사력을 보여줍니다."),
        ("보라색 튤 드레스 Speak Now 커버", "Speak Now 시대 — 퍼플 드림",
         "어깨 너머의 시선과 보라 튤. 로맨스와 자기 표현이 만난 상징적인 커버입니다."),
        ("주황 모자 Red 시대 빈티지 카", "Red 시대 — 가을의 우울",
         "컨버터블, 벨벳 모자, 빨간 립. 맨나무 가을 풍경 속 더 성숙한 Red기의 감정을 담았습니다."),
        ("빨간 립과 갈매기 1989 커버", "1989 시대 — 완벽한 팝",
         "바람에 흩날리는 머리, 빨간 입술, 갈매기 낀 푸른 하늘. 팝 슈퍼스타로 완전히 변모한 자유를 상징합니다."),
        ("흑백 Reputation 커버", "Reputation 시대 — 어두운 재탄생",
         "취약함과 미디어에 대한 도전을 나란히 둔 흑백 초상. Reputation의 어둡고 강한 재창조입니다."),
        ("파스텔 Lover 시대 초상", "Lover 시대 — 파스텔 꿈",
         "파스텔 톤과 부드러운 빛. 사랑·행복·자기수용이 주제인 가장 로맨틱한 시기입니다."),
        ("안개 숲의 folklore/evermore Taylor", "folklore/evermore 시대 — 마법의 숲",
         "흑백 안개 숲과 어두운 코트. 인디 포크 서사와 속삭이는 비밀이 깃든 호평 앨범의 세계입니다."),
        ("긴 땋은 머리와 체크 코트 evermore", "evermore 시대 — 겨울의 고독",
         "허리까지 땋은 머리와 어스톤 체크 코트, 겨울 숲. folklore의 자매작다운 성찰적 분위기를 만듭니다."),
        ("파란 아이섀도와 성냥 Midnights 커버", "Midnights 시대 — 성찰의 빛",
         "파란 섀도, 빨간 립, 켜진 성냥. 한밤의 생각과 Midnights의 솔직한 작사를 담은 이미지입니다."),
        ("침대에 누운 TTPD 커버", "The Tortured Poets Department 시대 — 연약한 친밀함",
         "세피아, 침대에서 감은 눈. 매우 개인적인 앨범의 감정적 정직함과 시적인 이야기를 전합니다."),
    ],
)


BLOCK_RE = re.compile(
    r'<section class="game-explanation"[\s\S]*?</footer>',
    re.I,
)
TOGGLE_SHOW_RE = re.compile(r"toggleText\.textContent = 'Show More Eras';")
TOGGLE_HIDE_RE = re.compile(r"toggleText\.textContent = 'Hide All Eras';")
BG_ALT_RE = re.compile(
    r'(<img src="[^"]*taylor-swift\.jpg" alt=")[^"]*(" class="background-image">)'
)


def render_block(loc: str, data: dict, img_prefix: str) -> str:
    eras_html = []
    for i, (alt, h3, p) in enumerate(data["eras"], start=1):
        src = f"{img_prefix}{i}.jpg"
        item = f"""        <div class="era-description-item">
        <img src="{src}" alt="{alt}">
        <h3>{h3}</h3>
        <p>{p}</p>
      </div>"""
        eras_html.append(item)
        if i == 3:
            eras_html.append(
                f"""      
      <!-- Toggle button after first 3 eras -->
      <div class="toggle-button-container">
        <button class="toggle-eras" onclick="toggleEras()" aria-label="{data['toggle_aria']}">
          <span id="toggle-text">{data['show_more']}</span>
          <span class="toggle-icon">▼</span>
        </button>
      </div>"""
            )

    eras_joined = "\n".join(eras_html)
    return f"""<section class="game-explanation" aria-label="{data['how_aria']}">
      <h2>{data['how_h2']}</h2>
      <p>
        <strong class="important">{data['rules_label']}</strong> {data['rules_html']}
      </p>
      <p>
        <strong>{data['eras_label']}</strong> {data['eras_intro_html']}
      </p>
    </section>
    <div class="era-description">
      <h2>{data['eras_h2']}</h2>
      <div class="eras-container" id="erasContainer">
{eras_joined}
      </div>
  </div>
  <hr>
  <footer class="footer">
    <p class="description">
      {data['footer_html']}
    </p>
    <p class="copyright">
      © 2024 <a href="https://2048hub.com" target="_blank" rel="noopener">2048hub.com</a> - {data['copyright_suffix']}
    </p>
  </footer>"""


def patch_file(path: Path, loc: str) -> bool:
    data = LOCALES[loc]
    text = path.read_text(encoding="utf-8")
    # Detect img prefix used in this locale file
    m = re.search(r'src="([^"]*?style/)1\.jpg"', text)
    img_prefix = m.group(1) if m else f"/{SLUG}/style/"
    block = render_block(loc, data, img_prefix)
    new, n = BLOCK_RE.subn(block, text, count=1)
    if n != 1:
        print(f"FAIL block replace: {path}")
        return False
    # JS toggle labels by nearby expand/collapse icon
    new = re.sub(
        r"toggleText\.textContent\s*=\s*[^;]+;\s*\n\s*toggleIcon\.textContent\s*=\s*'▲';",
        f"toggleText.textContent = {data['hide_all']!r};\n        toggleIcon.textContent = '▲';",
        new,
    )
    new = re.sub(
        r"toggleText\.textContent\s*=\s*[^;]+;\s*\n\s*toggleIcon\.textContent\s*=\s*'▼';",
        f"toggleText.textContent = {data['show_more']!r};\n        toggleIcon.textContent = '▼';",
        new,
    )

    bg_alt = {
        "ja": "Taylor Swift 2048 背景画像",
        "es": "Imagen de fondo de Taylor Swift 2048",
        "fr": "Image d'arrière-plan Taylor Swift 2048",
        "it": "Immagine di sfondo Taylor Swift 2048",
        "pt": "Imagem de fundo Taylor Swift 2048",
        "de": "Hintergrundbild Taylor Swift 2048",
        "tr": "Taylor Swift 2048 arka plan görseli",
        "ko": "Taylor Swift 2048 배경 이미지",
    }[loc]
    new2, n2 = BG_ALT_RE.subn(rf"\1{bg_alt}\2", new, count=1)
    if n2:
        new = new2

    path.write_text(new, encoding="utf-8")
    return True


def main() -> None:
    ok = 0
    for loc in LOCALES:
        path = ROOT / loc / SLUG / "index.html"
        if not path.is_file():
            print("missing", path)
            continue
        if patch_file(path, loc):
            ok += 1
            print("patched", path.relative_to(ROOT).as_posix())
    print(f"done {ok}/{len(LOCALES)}")


if __name__ == "__main__":
    main()
