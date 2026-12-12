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
    var resizeTimer = null;
    var markedReady = false;

    function escapeHtml(text) {
        var node = document.createElement('span');
        node.textContent = text;
        return node.innerHTML;
    }

    /* Keep SEO/FAQ at the end of body so the game always comes first in flow. */
    function pinGameAbout() {
        var about = document.querySelector('.game-about');
        if (!about || !document.body) return about;
        document.body.appendChild(about);
        return about;
    }

    function markConstruct(node) {
        if (!node) return;
        if (node.tagName === 'CANVAS' || window.c3canvas) {
            document.documentElement.classList.add('hub-construct');
        }
    }

    function markGameReady() {
        if (markedReady) return;
        markedReady = true;
        document.documentElement.classList.add('hub-game-ready');
        if (resizeTimer) clearTimeout(resizeTimer);
        resizeTimer = setTimeout(function () {
            window.dispatchEvent(new Event('resize'));
        }, 50);
    }

    /* Construct appends canvas after .game-about; keep the game above the FAQ. */
    function keepCanvasBeforeAbout() {
        var about = document.querySelector('.game-about');
        if (!about || !about.parentNode) {
            /* Non-Construct / no FAQ: still mark ready so CSS does not clip. */
            if (document.querySelector('canvas') || window.c3canvas) {
                markConstruct(document.querySelector('canvas') || window.c3canvas);
                markGameReady();
            } else {
                markGameReady();
            }
            return;
        }

        function relocate(node) {
            if (!node || node.tagName !== 'CANVAS') return;
            markConstruct(node);
            if (node.parentNode !== about.parentNode) {
                markGameReady();
                return;
            }
            if (about.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING) {
                about.parentNode.insertBefore(node, about);
            }
            markGameReady();
        }

        var kids = about.parentNode.childNodes;
        for (var i = 0; i < kids.length; i++) {
            relocate(kids[i]);
        }

        /* Classic DOM games already have playable UI; reveal FAQ immediately. */
        if (!markedReady && !document.querySelector('canvas') && !window.c3canvas) {
            markGameReady();
        }

        var observer = new MutationObserver(function (mutations) {
            for (var m = 0; m < mutations.length; m++) {
                var added = mutations[m].addedNodes;
                for (var n = 0; n < added.length; n++) {
                    relocate(added[n]);
                }
            }
            if (window.c3canvas) {
                markConstruct(window.c3canvas);
                relocate(window.c3canvas);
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

        pinGameAbout();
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

        document.body.insertBefore(bar, document.body.firstChild);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
