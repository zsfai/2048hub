/**
 * One explicit thumbnail per game. Only art that depicts that game.
 * No shared OG posters, no generic favicon fallback.
 */
(function (global) {
    var SLUG_TO_GAME_ID = {
        'byd-cars': '2048-byd-cars',
        '2048cupcakes-christmas': '2048-cupcakes-christmas'
    };

    var GAME_THUMBS = {
        'classic-2048': '/hub-icons/classic.svg',
        'flower-field': '/flower-field/favicon.svg',
        'taylor-swift-2048': '/taylor-swift-2048/style/2.jpg',
        '2048-cupcakes': '/2048-cupcakes/style/img/128.jpg',
        '2048-cupcakes-christmas': '/hub-icons/xmas.svg',
        '2048-princess': '/2048-princess/style/2.png',
        '2048-cats': '/2048-cats/style/128.jpg',
        '2048-minecraft': '/2048-minecraft/2048_files/images/128.gif',
        'couch-2048': '/couch-2048/favicon.svg',
        'card-2048': '/card-2048/icons/icon-512.png',
        '2048-byd-cars': '/byd-cars/style/img/8192.jpg',
        'flappy-2048': '/hub-icons/flappy.svg',
        'doge-2048': '/doge-2048/img/144/doge-sunglasses-114.gif',
        '2048-remastered': '/2048-remastered/icons/icon-512.png',
        'hex-2048': '/hub-icons/hex.svg',
        'out-of-control-ark': '/hub-icons/ark.svg',
        'schulte-grid': '/hub-icons/schulte.svg',
        'parity': '/hub-icons/parity.svg',
        'xx142-b2exe': '/hub-icons/xx142.svg',
        'blackholesquare': '/hub-icons/blackhole.svg',
        'breakout': '/hub-icons/breakout.svg',
        'captaincallisto': '/hub-icons/callisto.svg',
        'chromedino': '/hub-icons/dino.svg',
        'geometrydash': '/hub-icons/geometry.svg',
        'pacman-3d': '/hub-icons/pacman.svg',
        'volley-random-unblocked': '/hub-icons/volley.svg',
        'basket-random-unblocked': '/hub-icons/basket.svg',
        'basketball-legends-unblocked': '/hub-icons/legends.svg',
        'boxing-random-unblocked': '/hub-icons/boxing.svg',
        'unblocked-games': '/hub-icons/unblocked.svg',
        'monkey-mart': '/hub-icons/monkey.svg',
        'astro-math': '/astro-math/assets/images/asteroid.png',
        '8-puzzle': '/hub-icons/puzzle8.svg',
        'nerdle': '/hub-icons/nerdle.svg',
        'sudoku': '/hub-icons/sudoku.svg',
        'kakuro': '/hub-icons/kakuro.svg'
    };

    var WELCOME_FEATURED = [
        'classic-2048',
        'flower-field',
        '2048-cupcakes',
        'taylor-swift-2048',
        'flappy-2048',
        '2048-minecraft'
    ];

    function normalizeKey(key) {
        if (!key) return '';
        return SLUG_TO_GAME_ID[key] || key;
    }

    function thumbCandidates(key) {
        var id = normalizeKey(key);
        var path = GAME_THUMBS[id];
        return path ? [path] : [];
    }

    function slugFromHref(href) {
        try {
            var u = new URL(href, global.location.origin);
            var parts = u.pathname.split('/').filter(Boolean);
            var locales = { ja: 1, es: 1, fr: 1, it: 1, pt: 1, de: 1, tr: 1, ko: 1 };
            if (parts.length && locales[parts[0]]) {
                parts.shift();
            }
            return parts[0] || '';
        } catch (e) {
            return '';
        }
    }

    function resolveKey(linkOrKey) {
        if (typeof linkOrKey === 'string') return normalizeKey(linkOrKey);
        if (!linkOrKey || !linkOrKey.getAttribute) return '';
        var id = linkOrKey.getAttribute('data-game-id');
        if (id) return normalizeKey(id);
        return normalizeKey(slugFromHref(linkOrKey.getAttribute('href') || ''));
    }

    function mountThumb(container, key, mark) {
        if (!container || !key) return;
        if (container.classList.contains('has-thumb') || container.dataset.thumbMounting === '1') {
            return;
        }
        container.dataset.thumbMounting = '1';
        var markText = (mark || container.textContent || '').trim() || '·';
        container.dataset.mark = markText;

        var list = thumbCandidates(key);
        tryThumb(container, list, 0, markText);
    }

    function tryThumb(container, list, index, markText) {
        if (index >= list.length) {
            container.classList.remove('has-thumb');
            container.textContent = markText;
            return;
        }

        var img = new Image();
        img.className = 'game-thumb';
        img.alt = '';
        img.decoding = 'async';
        img.onload = function () {
            container.textContent = '';
            container.classList.add('has-thumb');
            container.appendChild(img);
        };
        img.onerror = function () {
            tryThumb(container, list, index + 1, markText);
        };
        img.src = list[index];
    }

    function decorateQuickLinks(root) {
        var scope = root || document;
        scope.querySelectorAll('.game-link-item .game-link-icon').forEach(function (icon) {
            var link = icon.closest('.game-link-item');
            var key = resolveKey(link);
            if (!key) return;
            mountThumb(icon, key, icon.textContent);
        });
    }

    function decorateWelcome(welcomeEl) {
        if (!welcomeEl || welcomeEl.querySelector('.welcome-showcase')) return;

        var strip = document.createElement('div');
        strip.className = 'welcome-showcase';
        strip.setAttribute('aria-hidden', 'true');

        WELCOME_FEATURED.forEach(function (id) {
            var tile = document.createElement('div');
            tile.className = 'welcome-showcase__tile hub-thumb';
            var list = thumbCandidates(id);
            tryThumb(tile, list, 0, '');
            strip.appendChild(tile);
        });

        var anchor = welcomeEl.querySelector('.welcome-icon');
        if (anchor) {
            welcomeEl.insertBefore(strip, anchor);
            anchor.classList.add('welcome-icon--compact');
        } else {
            welcomeEl.insertBefore(strip, welcomeEl.firstChild);
        }
    }

    global.HubGameArt = {
        thumbCandidates: thumbCandidates,
        mountThumb: mountThumb,
        decorateQuickLinks: decorateQuickLinks,
        decorateWelcome: decorateWelcome,
        resolveKey: resolveKey
    };
})(typeof window !== 'undefined' ? window : globalThis);