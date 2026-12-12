// Hub guide articles
window.hubGuides = [
    { title: "How to Beat 2048", url: "https://2048hub.com/guides/how-to-beat-2048/" },
    { title: "10 Best 2048 Variants in 2026", url: "https://2048hub.com/guides/10-2048-variants-2026/" },
    { title: "How to Reach 4096 and 8192", url: "https://2048hub.com/guides/how-to-reach-4096-8192/" },
    { title: "2048 vs Threes! and History", url: "https://2048hub.com/guides/2048-vs-threes-history/" },
    { title: "Corner vs Snake in 2048", url: "https://2048hub.com/guides/corner-vs-snake-2048/" },
    { title: "Hex 2048 Strategy", url: "https://2048hub.com/guides/hex-2048-strategy-guide/" },
    { title: "Couch 2048 Tips", url: "https://2048hub.com/guides/couch-2048-guide/" },
    { title: "Flappy 2048 Tips", url: "https://2048hub.com/guides/flappy-2048-guide/" },
    { title: "2048 Cupcakes Guide", url: "https://2048hub.com/guides/cupcakes-2048-guide/" },
    { title: "2048, Sudoku, Kakuro Stack", url: "https://2048hub.com/guides/brain-training-number-puzzles/" },
    { title: "2048 for Classroom Brain Breaks", url: "https://2048hub.com/guides/classroom-brain-breaks-2048/" },
    { title: "Mobile 2048 Touch Tips", url: "https://2048hub.com/guides/mobile-touch-2048-tips/" },
    { title: "2048 Remastered and Undo", url: "https://2048hub.com/guides/remastered-undo-practice/" },
    { title: "Meme and Theme 2048 Variants", url: "https://2048hub.com/guides/meme-theme-2048-variants/" },
    { title: "Schulte Grid + 2048 Warmup", url: "https://2048hub.com/guides/schulte-grid-focus-training/" },
];
window.renderHubGuides = function(container) {
    if (!container || !window.hubGuides || !window.hubGuides.length) return;
    if (container.querySelector('a')) return;
    var parts = ['<a href="https://2048hub.com/guides/">All guides</a>'];
    window.hubGuides.forEach(function(guide) {
        parts.push('<span class="hub-guides-sep" aria-hidden="true"> · </span>');
        parts.push('<a href="' + guide.url + '">' + guide.title + '</a>');
    });
    parts.push('<span class="hub-guides-sep" aria-hidden="true"> · </span><a href="https://2048hub.com/about/">About</a>');
    parts.push('<span class="hub-guides-sep" aria-hidden="true"> · </span><a href="https://2048hub.com/privacy/">Privacy</a>');
    container.innerHTML = parts.join('');
};