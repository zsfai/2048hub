// Hub guide articles. Localized slugs point at /{lang}/guides/ when the page is translated.
window.LOCALIZED_GUIDE_SLUGS = ["how-to-beat-2048", "10-2048-variants-2026"];
window.hubGuides = [
    { title: "How to Beat 2048", slug: "how-to-beat-2048", url: "https://2048hub.com/guides/how-to-beat-2048/" },
    { title: "10 Best 2048 Variants in 2026", slug: "10-2048-variants-2026", url: "https://2048hub.com/guides/10-2048-variants-2026/" },
    { title: "How to Reach 4096 and 8192", slug: "how-to-reach-4096-8192", url: "https://2048hub.com/guides/how-to-reach-4096-8192/" },
    { title: "2048 vs Threes! and History", slug: "2048-vs-threes-history", url: "https://2048hub.com/guides/2048-vs-threes-history/" },
    { title: "Corner vs Snake in 2048", slug: "corner-vs-snake-2048", url: "https://2048hub.com/guides/corner-vs-snake-2048/" },
    { title: "Hex 2048 Strategy", slug: "hex-2048-strategy-guide", url: "https://2048hub.com/guides/hex-2048-strategy-guide/" },
    { title: "Couch 2048 Tips", slug: "couch-2048-guide", url: "https://2048hub.com/guides/couch-2048-guide/" },
    { title: "Flappy 2048 Tips", slug: "flappy-2048-guide", url: "https://2048hub.com/guides/flappy-2048-guide/" },
    { title: "2048 Cupcakes Guide", slug: "cupcakes-2048-guide", url: "https://2048hub.com/guides/cupcakes-2048-guide/" },
    { title: "2048, Sudoku, and Kakuro", slug: "brain-training-number-puzzles", url: "https://2048hub.com/guides/brain-training-number-puzzles/" },
    { title: "2048 for Classroom Brain Breaks", slug: "classroom-brain-breaks-2048", url: "https://2048hub.com/guides/classroom-brain-breaks-2048/" },
    { title: "Mobile 2048 Touch Tips", slug: "mobile-touch-2048-tips", url: "https://2048hub.com/guides/mobile-touch-2048-tips/" },
    { title: "2048 Remastered and Undo", slug: "remastered-undo-practice", url: "https://2048hub.com/guides/remastered-undo-practice/" },
    { title: "Meme and Theme 2048 Variants", slug: "meme-theme-2048-variants", url: "https://2048hub.com/guides/meme-theme-2048-variants/" },
    { title: "Schulte Grid and 2048 Warmup", slug: "schulte-grid-focus-training", url: "https://2048hub.com/guides/schulte-grid-focus-training/" },
    { title: "Unblocked games for a short break", slug: "unblocked-games", url: "https://2048hub.com/unblocked-games/" },
];
window.renderHubGuides = function(container) {
    if (!container || !window.hubGuides || !window.hubGuides.length) return;
    if (container.querySelector('a')) return;
    var m = location.pathname.match(/^\/(ja|es|fr|it|pt|de|tr|ko)(\/|$)/);
    var loc = m ? m[1] : '';
    var full = { ja: 1, es: 1, fr: 1, it: 1, pt: 1, de: 1, tr: 1, ko: 1 };
    var labels = { ja: 'すべてのガイド', es: 'Todas las guías', fr: 'Tous les guides', it: 'Tutte le guide', pt: 'Todos os guias', de: 'Alle Anleitungen', tr: 'Tüm rehberler', ko: '모든 공략' };
    var allHref = loc ? 'https://2048hub.com/' + loc + '/guides/' : 'https://2048hub.com/guides/';
    var parts = ['<a href="' + allHref + '">' + (labels[loc] || 'All guides') + '</a>'];
    window.hubGuides.forEach(function(guide) {
        var url = guide.url;
        if (loc && full[loc] && window.LOCALIZED_GUIDE_SLUGS.indexOf(guide.slug) !== -1) {
            url = 'https://2048hub.com/' + loc + '/guides/' + guide.slug + '/';
        }
        parts.push('<span class="hub-guides-sep" aria-hidden="true"> · </span>');
        parts.push('<a href="' + url + '">' + guide.title + '</a>');
    });
    parts.push('<span class="hub-guides-sep" aria-hidden="true"> · </span><a href="https://2048hub.com/about/">About</a>');
    parts.push('<span class="hub-guides-sep" aria-hidden="true"> · </span><a href="https://2048hub.com/privacy/">Privacy</a>');
    container.innerHTML = parts.join('');
};
