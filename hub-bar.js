(function () {
    if (window.self !== window.top) return;

    var script = document.currentScript;
    if (!script) {
        var scripts = document.getElementsByTagName('script');
        for (var i = scripts.length - 1; i >= 0; i--) {
            if (scripts[i].src && scripts[i].src.indexOf('hub-bar.js') !== -1) {
                script = scripts[i];
                break;
            }
        }
    }
    if (!script) return;

    var cssHref = script.src.replace(/hub-bar\.js(\?.*)?$/, 'hub-bar.css');
    if (!document.querySelector('link[data-hub-bar]')) {
        var link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = cssHref;
        link.setAttribute('data-hub-bar', '');
        document.head.appendChild(link);
    }

    var title = script.getAttribute('data-hub-title') || '';
    if (!title) {
        title = document.title.replace(/\s*\|\s*2048\s*Hub\s*$/i, '').trim();
    }

    var hubHome = script.getAttribute('data-hub-home') || 'https://2048hub.com/';
    var backAria = script.getAttribute('data-hub-back-aria') || 'Back to 2048 Hub';

    function escapeHtml(text) {
        var node = document.createElement('span');
        node.textContent = text;
        return node.innerHTML;
    }

    /* Construct appends canvas after .game-about; keep the game above the FAQ. */
    function keepCanvasBeforeAbout() {
        var about = document.querySelector('.game-about');
        if (!about || !about.parentNode) return;

        function relocate(node) {
            if (!node || node.tagName !== 'CANVAS') return;
            if (node.parentNode !== about.parentNode) return;
            if (about.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING) {
                about.parentNode.insertBefore(node, about);
            }
        }

        var kids = about.parentNode.childNodes;
        for (var i = 0; i < kids.length; i++) {
            relocate(kids[i]);
        }

        var observer = new MutationObserver(function (mutations) {
            for (var m = 0; m < mutations.length; m++) {
                var added = mutations[m].addedNodes;
                for (var n = 0; n < added.length; n++) {
                    relocate(added[n]);
                }
            }
        });
        observer.observe(about.parentNode, { childList: true });
    }

    function init() {
        if (document.getElementById('hub-bar')) return;

        /* Fullscreen canvas engines (Defold/Unity) break if html/body become scrollable. */
        var layout = script.getAttribute('data-hub-layout') || '';
        if (layout !== 'fixed') {
            document.documentElement.classList.add('hub-bar-active');
        }

        keepCanvasBeforeAbout();

        var bar = document.createElement('header');
        bar.id = 'hub-bar';
        bar.className = 'hub-bar';
        bar.innerHTML =
            '<div class="hub-bar-inner">' +
                '<a href="' + hubHome + '" class="hub-bar-logo" aria-label="' + escapeHtml(backAria) + '">' +
                    '<span class="hub-bar-logo-num">2048</span><span class="hub-bar-logo-text">Hub</span>' +
                '</a>' +
                (title ? '<span class="hub-bar-divider"></span><span class="hub-bar-title">' + escapeHtml(title) + '</span>' : '') +
            '</div>';

        document.body.appendChild(bar);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
