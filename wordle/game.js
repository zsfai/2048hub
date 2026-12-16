(function () {
  "use strict";

  var LEN = 5;
  var MAX_GUESSES = 6;
  var EPOCH = Date.UTC(2026, 11, 16);
  var STORE = {
    daily: "hub_wordle_daily_v1",
    practice: "hub_wordle_practice_v1",
    stats: "hub_wordle_stats_v1",
    settings: "hub_wordle_settings_v1",
    help: "hub_wordle_seen_help_v1"
  };
  var ROWS = [
    ["q", "w", "e", "r", "t", "y", "u", "i", "o", "p"],
    ["a", "s", "d", "f", "g", "h", "j", "k", "l"],
    ["Enter", "z", "x", "c", "v", "b", "n", "m", "Back"]
  ];
  var RANK = { absent: 1, present: 2, correct: 3 };

  var answers = window.WORDLE_ANSWERS || [];
  var allowed = new Set(window.WORDLE_ALLOWED || []);
  answers.forEach(function (word) { allowed.add(word); });

  var boardEl = document.getElementById("board");
  var keyboardEl = document.getElementById("keyboard");
  var statusEl = document.getElementById("status");
  var metaEl = document.getElementById("puzzle-meta");
  var endPanel = document.getElementById("end-panel");
  var endMessage = document.getElementById("end-message");
  var countdownEl = document.getElementById("countdown");
  var statsCountdown = document.getElementById("stats-countdown");
  var shareBtn = document.getElementById("share-btn");
  var practiceBtn = document.getElementById("practice-btn");
  var statsShare = document.getElementById("stats-share");
  var hardToggle = document.getElementById("hard-toggle");
  var contrastToggle = document.getElementById("contrast-toggle");
  var modeDaily = document.getElementById("mode-daily");
  var modePractice = document.getElementById("mode-practice");
  var I18N = Object.assign({
    daily: "Daily",
    practice: "Practice",
    hard: "Hard",
    dailyMeta: "Daily #{n}",
    practiceMeta: "Practice",
    correct: "correct",
    present: "in the word, wrong place",
    absent: "not in the word",
    empty: "Empty",
    enter: "Enter",
    backspace: "Backspace",
    nextPuzzle: "Next daily puzzle in {time}",
    wins: ["Genius", "Magnificent", "Impressive", "Splendid", "Great", "Phew"],
    solved: "Solved",
    wordWas: "The word was {word}",
    newPractice: "New practice",
    played: "Played",
    winPct: "Win %",
    streak: "Current streak",
    maxStreak: "Max streak",
    copied: "Copied results to clipboard",
    copyFailed: "Could not copy.",
    notEnough: "Not enough letters",
    notInList: "Not in word list",
    greenLock: "Letter {n} must be {letter}",
    needOne: "Guess must contain {letter}",
    needMany: "Guess must contain {n} {letter}s"
  }, window.WORDLE_I18N || {});

  function t(key, vars) {
    var text = I18N[key];
    if (text == null) text = key;
    if (!vars) return text;
    return String(text).replace(/\{(\w+)\}/g, function (_, name) {
      return vars[name] == null ? "" : String(vars[name]);
    });
  }

  function localizeHard(message) {
    var match = /^(\d)(?:st|nd|rd|th) letter must be ([A-Z])$/.exec(message);
    if (match) return t("greenLock", { n: match[1], letter: match[2] });
    match = /^Guess must contain (\d+) ([A-Z])s$/.exec(message);
    if (match) return t("needMany", { n: match[1], letter: match[2] });
    match = /^Guess must contain ([A-Z])$/.exec(message);
    if (match) return t("needOne", { letter: match[1] });
    return message;
  }

  var settings = loadSettings();
  var stats = loadStats();
  var mode = "daily";
  var game = null;
  var busy = false;
  var tiles = [];
  var keys = {};
  var countdownTimer = null;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var darkQuery = window.matchMedia("(prefers-color-scheme: dark)");

  function readStore(key, fallback) {
    try {
      var raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (err) {
      return fallback;
    }
  }

  function writeStore(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (err) {}
  }

  function readSession(key, fallback) {
    try {
      var raw = sessionStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (err) {
      return fallback;
    }
  }

  function writeSession(key, value) {
    try {
      sessionStorage.setItem(key, JSON.stringify(value));
    } catch (err) {}
  }

  function loadSettings() {
    var saved = readStore(STORE.settings, null) || {};
    return {
      theme: saved.theme === "dark" || saved.theme === "light" ? saved.theme : "system",
      contrast: !!saved.contrast
    };
  }

  function loadStats() {
    var saved = readStore(STORE.stats, null) || {};
    var dist = Array.isArray(saved.dist) ? saved.dist.slice(0, 6) : [];
    while (dist.length < 6) dist.push(0);
    return {
      played: saved.played || 0,
      wins: saved.wins || 0,
      streak: saved.streak || 0,
      maxStreak: saved.maxStreak || 0,
      dist: dist,
      lastWinDay: typeof saved.lastWinDay === "number" ? saved.lastWinDay : null,
      lastPlayedDay: typeof saved.lastPlayedDay === "number" ? saved.lastPlayedDay : null
    };
  }

  function utcDayIndex(date) {
    var stamp = Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate());
    return Math.floor((stamp - EPOCH) / 86400000);
  }

  function dayIndex() {
    return Math.max(0, utcDayIndex(new Date()));
  }

  function puzzleNumber() {
    return dayIndex() + 1;
  }

  function dailyAnswer() {
    if (!answers.length) return "crane";
    return answers[dayIndex() % answers.length];
  }

  function randomAnswer(exclude) {
    if (!answers.length) return "crane";
    var word = answers[Math.floor(Math.random() * answers.length)];
    var guard = 0;
    while (word === exclude && guard < 8) {
      word = answers[Math.floor(Math.random() * answers.length)];
      guard += 1;
    }
    return word;
  }

  function emptyGame(answer, hard) {
    return {
      answer: answer,
      guesses: [],
      marks: [],
      current: "",
      hard: !!hard,
      done: false,
      won: false
    };
  }

  function loadDaily() {
    var day = dayIndex();
    var saved = readStore(STORE.daily, null);
    var hard = saved && saved.day === day ? !!saved.hard : false;
    var next = emptyGame(dailyAnswer(), hard);
    if (saved && saved.day === day && Array.isArray(saved.guesses)) {
      next.guesses = saved.guesses.slice(0, MAX_GUESSES);
      next.current = typeof saved.current === "string" ? saved.current.slice(0, LEN) : "";
      next.done = !!saved.done;
      next.won = !!saved.won;
      next.marks = next.guesses.map(function (guess) {
        return WordleScore.evaluateGuess(guess, next.answer);
      });
      if (next.guesses.length >= MAX_GUESSES && !next.won) next.done = true;
      if (next.guesses.indexOf(next.answer) !== -1) {
        next.won = true;
        next.done = true;
      }
    }
    if (stats.streak > 0 && stats.lastWinDay !== day && stats.lastWinDay !== day - 1) {
      stats.streak = 0;
      writeStore(STORE.stats, stats);
    }
    return next;
  }

  function saveDaily() {
    if (mode !== "daily" || !game) return;
    writeStore(STORE.daily, {
      day: dayIndex(),
      hard: game.hard,
      guesses: game.guesses,
      current: game.current,
      done: game.done,
      won: game.won
    });
  }

  function loadPractice() {
    var saved = readSession(STORE.practice, null);
    if (saved && saved.answer && allowed.has(saved.answer)) {
      var next = emptyGame(saved.answer, !!saved.hard);
      next.guesses = Array.isArray(saved.guesses) ? saved.guesses.slice(0, MAX_GUESSES) : [];
      next.current = typeof saved.current === "string" ? saved.current.slice(0, LEN) : "";
      next.done = !!saved.done;
      next.won = !!saved.won;
      next.marks = next.guesses.map(function (guess) {
        return WordleScore.evaluateGuess(guess, next.answer);
      });
      return next;
    }
    return emptyGame(randomAnswer(dailyAnswer()), false);
  }

  function savePractice() {
    if (mode !== "practice" || !game) return;
    writeSession(STORE.practice, {
      answer: game.answer,
      hard: game.hard,
      guesses: game.guesses,
      current: game.current,
      done: game.done,
      won: game.won
    });
  }

  function saveGame() {
    if (mode === "daily") saveDaily();
    else savePractice();
  }

  function applyTheme() {
    var dark = settings.theme === "dark" || (settings.theme === "system" && darkQuery.matches);
    document.documentElement.classList.toggle("theme-dark", dark);
    document.documentElement.classList.toggle("high-contrast", settings.contrast);
    document.documentElement.classList.toggle("reduce-motion", reduceMotion);
    document.documentElement.style.colorScheme = dark ? "dark" : "light";
  }

  function setStatus(text, isError) {
    statusEl.textContent = text || "";
    statusEl.classList.toggle("error", !!isError);
  }

  function markLabel(mark) {
    if (mark === "correct") return t("correct");
    if (mark === "present") return t("present");
    if (mark === "absent") return t("absent");
    return t("empty");
  }

  function buildBoard() {
    boardEl.innerHTML = "";
    tiles = [];
    for (var r = 0; r < MAX_GUESSES; r++) {
      var row = document.createElement("div");
      row.className = "row";
      row.setAttribute("role", "row");
      var cells = [];
      for (var c = 0; c < LEN; c++) {
        var tile = document.createElement("div");
        tile.className = "tile";
        tile.setAttribute("role", "gridcell");
        row.appendChild(tile);
        cells.push(tile);
      }
      boardEl.appendChild(row);
      tiles.push(cells);
    }
  }

  function buildKeyboard() {
    keyboardEl.innerHTML = "";
    keys = {};
    ROWS.forEach(function (rowKeys) {
      var row = document.createElement("div");
      row.className = "key-row";
      rowKeys.forEach(function (label) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "key" + (label.length > 1 ? " wide" : "");
        btn.textContent = label === "Back" ? "⌫" : (label === "Enter" ? t("enter") : label);
        btn.setAttribute("data-key", label);
        btn.setAttribute("aria-label", label === "Back" ? t("backspace") : (label === "Enter" ? t("enter") : label));
        btn.addEventListener("click", function () { handleKey(label); });
        row.appendChild(btn);
        if (label.length === 1) keys[label] = btn;
      });
      keyboardEl.appendChild(row);
    });
  }

  function paintKeyHints() {
    Object.keys(keys).forEach(function (letter) {
      keys[letter].className = "key";
    });
    var best = {};
    game.guesses.forEach(function (guess, gi) {
      var marks = game.marks[gi] || [];
      for (var i = 0; i < LEN; i++) {
        var letter = guess.charAt(i);
        var mark = marks[i];
        if (!best[letter] || RANK[mark] > RANK[best[letter]]) best[letter] = mark;
      }
    });
    Object.keys(best).forEach(function (letter) {
      if (keys[letter]) keys[letter].classList.add(best[letter]);
    });
  }

  function paintBoard(revealRow) {
    for (var r = 0; r < MAX_GUESSES; r++) {
      var guess = game.guesses[r] || "";
      var marks = game.marks[r] || null;
      var current = r === game.guesses.length ? game.current : "";
      for (var c = 0; c < LEN; c++) {
        var tile = tiles[r][c];
        var letter = guess.charAt(c) || current.charAt(c) || "";
        tile.textContent = letter.toUpperCase();
        tile.className = "tile" + (letter ? " filled" : "");
        if (marks && revealRow !== r) {
          tile.classList.add(marks[c]);
          tile.setAttribute("aria-label", letter.toUpperCase() + ", " + markLabel(marks[c]));
        } else if (letter) {
          tile.setAttribute("aria-label", letter.toUpperCase());
        } else {
          tile.setAttribute("aria-label", t("empty"));
        }
      }
    }
    paintKeyHints();
  }

  function updateMeta() {
    if (mode === "daily") {
      metaEl.textContent = t("dailyMeta", { n: puzzleNumber() }) + (game.hard ? " · " + t("hard") : "");
    } else {
      metaEl.textContent = t("practiceMeta") + (game.hard ? " · " + t("hard") : "");
    }
    modeDaily.classList.toggle("is-active", mode === "daily");
    modePractice.classList.toggle("is-active", mode === "practice");
    modeDaily.setAttribute("aria-selected", mode === "daily" ? "true" : "false");
    modePractice.setAttribute("aria-selected", mode === "practice" ? "true" : "false");
  }

  function canChangeHard() {
    return game && game.guesses.length === 0 && !game.done;
  }

  function syncSettingsUi() {
    hardToggle.checked = !!(game && game.hard);
    hardToggle.disabled = !canChangeHard();
    contrastToggle.checked = settings.contrast;
    var radios = document.querySelectorAll('input[name="theme"]');
    for (var i = 0; i < radios.length; i++) radios[i].checked = radios[i].value === settings.theme;
  }

  function formatCountdown() {
    var now = new Date();
    var next = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate() + 1);
    var ms = Math.max(0, next - now.getTime());
    var total = Math.floor(ms / 1000);
    var h = String(Math.floor(total / 3600)).padStart(2, "0");
    var m = String(Math.floor((total % 3600) / 60)).padStart(2, "0");
    var s = String(total % 60).padStart(2, "0");
    return h + ":" + m + ":" + s;
  }

  function tickCountdown() {
    var text = t("nextPuzzle", { time: formatCountdown() });
    countdownEl.textContent = text;
    statsCountdown.textContent = text;
    if (dayIndex() !== (game && mode === "daily" ? loadDailyDay() : dayIndex())) {
      startMode("daily");
    }
  }

  function loadDailyDay() {
    var saved = readStore(STORE.daily, null);
    return saved && typeof saved.day === "number" ? saved.day : dayIndex();
  }

  function startCountdown() {
    countdownEl.hidden = mode !== "daily";
    statsCountdown.hidden = !(mode === "daily" && game && game.done);
    if (countdownTimer) clearInterval(countdownTimer);
    if (mode === "daily" && game && game.done) {
      tickCountdown();
      countdownTimer = setInterval(tickCountdown, 1000);
    }
  }

  function winLine(count) {
    return (I18N.wins && I18N.wins[count - 1]) || t("solved");
  }

  function showEnd() {
    if (!game.done) {
      endPanel.hidden = true;
      statsShare.hidden = true;
      startCountdown();
      return;
    }
    endPanel.hidden = false;
    endMessage.textContent = game.won
      ? winLine(game.guesses.length)
      : t("wordWas", { word: game.answer.toUpperCase() });
    practiceBtn.textContent = mode === "practice" ? t("newPractice") : t("practice");
    shareBtn.hidden = mode !== "daily";
    statsShare.hidden = mode !== "daily";
    startCountdown();
  }

  function recordDaily() {
    if (mode !== "daily" || !game.done) return;
    var day = dayIndex();
    if (stats.lastPlayedDay === day) return;
    stats.played += 1;
    stats.lastPlayedDay = day;
    if (game.won) {
      stats.wins += 1;
      stats.dist[game.guesses.length - 1] += 1;
      stats.streak = stats.lastWinDay === day - 1 ? stats.streak + 1 : 1;
      stats.maxStreak = Math.max(stats.maxStreak, stats.streak);
      stats.lastWinDay = day;
    } else {
      stats.streak = 0;
    }
    writeStore(STORE.stats, stats);
  }

  function renderStats() {
    var played = stats.played;
    var winPct = played ? Math.round((stats.wins / played) * 100) : 0;
    document.getElementById("stat-row").innerHTML =
      statCell(played, t("played")) +
      statCell(winPct, t("winPct")) +
      statCell(stats.streak, t("streak")) +
      statCell(stats.maxStreak, t("maxStreak"));
    var max = Math.max.apply(null, stats.dist.concat([1]));
    var current = mode === "daily" && game && game.won ? game.guesses.length : 0;
    document.getElementById("dist").innerHTML = stats.dist.map(function (count, i) {
      var width = Math.max(8, Math.round((count / max) * 100));
      var cls = current === i + 1 ? " current" : "";
      return '<div class="dist-row"><span>' + (i + 1) + '</span><div class="bar' + cls + '" style="width:' + width + '%">' + count + "</div></div>";
    }).join("");
    statsShare.hidden = !(mode === "daily" && game && game.done);
    startCountdown();
  }

  function statCell(value, label) {
    return '<div class="stat"><strong>' + value + "</strong><span>" + label + "</span></div>";
  }

  function shareText() {
    var score = game.won ? String(game.guesses.length) : "X";
    var hard = game.hard ? "*" : "";
    return "Wordle #" + puzzleNumber() + " " + score + "/6" + hard + "\n\n" +
      WordleScore.shareGrid(game.marks, settings.contrast);
  }

  function copyShare() {
    if (!game || !game.done || mode !== "daily") return;
    var text = shareText();
    function done() { setStatus(t("copied")); }
    function fail() { setStatus(t("copyFailed") + " " + text.replace(/\n/g, " "), true); }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text, done, fail); });
    } else {
      fallbackCopy(text, done, fail);
    }
  }

  function fallbackCopy(text, done, fail) {
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    try {
      if (document.execCommand("copy")) done();
      else fail();
    } catch (err) {
      fail();
    }
    document.body.removeChild(area);
  }

  function openModal(id) {
    document.getElementById(id).hidden = false;
    if (id === "stats-modal") renderStats();
    if (id === "settings-modal") syncSettingsUi();
  }

  function closeModal(id) {
    document.getElementById(id).hidden = true;
  }

  function modalOpen() {
    return !document.getElementById("help-modal").hidden ||
      !document.getElementById("stats-modal").hidden ||
      !document.getElementById("settings-modal").hidden;
  }

  function shakeRow() {
    var row = tiles[game.guesses.length][0].parentNode;
    row.classList.remove("shake");
    void row.offsetWidth;
    row.classList.add("shake");
  }

  function revealGuess(rowIndex, marks, after) {
    var delay = reduceMotion ? 0 : 280;
    var flip = reduceMotion ? 0 : 500;
    marks.forEach(function (mark, i) {
      setTimeout(function () {
        var tile = tiles[rowIndex][i];
        tile.classList.add("flip");
        setTimeout(function () {
          tile.classList.remove("filled");
          tile.classList.add(mark);
          tile.setAttribute("aria-label", tile.textContent + ", " + markLabel(mark));
        }, reduceMotion ? 0 : 240);
      }, i * delay);
    });
    setTimeout(after, marks.length * delay + flip);
  }

  function finishGame() {
    game.done = true;
    game.won = game.guesses[game.guesses.length - 1] === game.answer;
    paintKeyHints();
    if (game.won && !reduceMotion) {
      tiles[game.guesses.length - 1].forEach(function (tile, i) {
        setTimeout(function () { tile.classList.add("win"); }, i * 80);
      });
    }
    recordDaily();
    saveGame();
    showEnd();
    setStatus("");
    if (mode === "daily") setTimeout(function () { openModal("stats-modal"); }, reduceMotion ? 200 : 900);
    busy = false;
  }

  function submitGuess() {
    if (!game || game.done || busy) return;
    if (game.current.length < LEN) {
      setStatus(t("notEnough"), true);
      shakeRow();
      return;
    }
    if (!allowed.has(game.current)) {
      setStatus(t("notInList"), true);
      shakeRow();
      return;
    }
    if (game.hard) {
      var history = game.guesses.map(function (guess, i) {
        return { guess: guess, marks: game.marks[i] };
      });
      var hardError = WordleScore.hardModeError(game.current, history);
      if (hardError) {
        setStatus(localizeHard(hardError), true);
        shakeRow();
        return;
      }
    }
    var guess = game.current;
    var marks = WordleScore.evaluateGuess(guess, game.answer);
    var rowIndex = game.guesses.length;
    game.guesses.push(guess);
    game.marks.push(marks);
    game.current = "";
    busy = true;
    setStatus("");
    saveGame();
    revealGuess(rowIndex, marks, function () {
      paintKeyHints();
      if (guess === game.answer || game.guesses.length >= MAX_GUESSES) finishGame();
      else {
        busy = false;
        saveGame();
      }
    });
  }

  function handleKey(key) {
    if (modalOpen() || busy || !game) return;
    if (game.done) return;
    if (key === "Enter") {
      submitGuess();
      return;
    }
    if (key === "Back" || key === "Backspace") {
      game.current = game.current.slice(0, -1);
      setStatus("");
      paintBoard();
      saveGame();
      return;
    }
    if (!/^[a-z]$/.test(key)) return;
    if (game.current.length >= LEN) return;
    game.current += key;
    setStatus("");
    paintBoard();
    var tile = tiles[game.guesses.length][game.current.length - 1];
    tile.classList.add("pop");
    saveGame();
  }

  function startMode(nextMode) {
    mode = nextMode === "practice" ? "practice" : "daily";
    busy = false;
    game = mode === "daily" ? loadDaily() : loadPractice();
    setStatus("");
    updateMeta();
    paintBoard();
    showEnd();
    syncSettingsUi();
    saveGame();
  }

  function startPractice(fresh) {
    if (fresh) {
      var hard = canChangeHard() ? game.hard : false;
      game = emptyGame(randomAnswer(game ? game.answer : dailyAnswer()), hard);
      mode = "practice";
      busy = false;
      setStatus("");
      updateMeta();
      paintBoard();
      showEnd();
      saveGame();
      return;
    }
    startMode("practice");
  }

  document.getElementById("help-btn").addEventListener("click", function () { openModal("help-modal"); });
  document.getElementById("stats-btn").addEventListener("click", function () { openModal("stats-modal"); });
  document.getElementById("settings-btn").addEventListener("click", function () { openModal("settings-modal"); });
  document.querySelectorAll("[data-close]").forEach(function (btn) {
    btn.addEventListener("click", function () { closeModal(btn.getAttribute("data-close")); });
  });
  document.querySelectorAll(".modal").forEach(function (modal) {
    modal.addEventListener("click", function (event) {
      if (event.target === modal) closeModal(modal.id);
    });
  });

  modeDaily.addEventListener("click", function () { startMode("daily"); });
  modePractice.addEventListener("click", function () { startMode("practice"); });
  shareBtn.addEventListener("click", copyShare);
  statsShare.addEventListener("click", copyShare);
  practiceBtn.addEventListener("click", function () { startPractice(true); });

  hardToggle.addEventListener("change", function () {
    if (!canChangeHard()) {
      hardToggle.checked = game.hard;
      return;
    }
    game.hard = hardToggle.checked;
    updateMeta();
    saveGame();
  });

  contrastToggle.addEventListener("change", function () {
    settings.contrast = contrastToggle.checked;
    writeStore(STORE.settings, settings);
    applyTheme();
  });

  document.querySelectorAll('input[name="theme"]').forEach(function (radio) {
    radio.addEventListener("change", function () {
      if (!radio.checked) return;
      settings.theme = radio.value;
      writeStore(STORE.settings, settings);
      applyTheme();
    });
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeModal("help-modal");
      closeModal("stats-modal");
      closeModal("settings-modal");
      return;
    }
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.key === "Enter" || event.key === "Backspace") {
      event.preventDefault();
      handleKey(event.key);
      return;
    }
    if (/^[a-zA-Z]$/.test(event.key)) {
      event.preventDefault();
      handleKey(event.key.toLowerCase());
    }
  });

  if (darkQuery.addEventListener) {
    darkQuery.addEventListener("change", function () {
      if (settings.theme === "system") applyTheme();
    });
  }

  buildBoard();
  buildKeyboard();
  applyTheme();
  startMode("daily");

  try {
    if (!localStorage.getItem(STORE.help)) {
      openModal("help-modal");
      localStorage.setItem(STORE.help, "1");
    }
  } catch (err) {
    openModal("help-modal");
  }
})();
