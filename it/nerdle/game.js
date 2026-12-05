(function () {
  "use strict";

  var LEN = 8;
  var MAX_GUESSES = 6;
  var STORAGE_KEY = "hub_nerdle_v1";
  var OPS = ["+", "-", "*", "/"];

  var root = document.getElementById("game-container");
  var boardEl = document.getElementById("board");
  var keyboardEl = document.getElementById("keyboard");
  var statusEl = document.getElementById("status");
  var timerEl = document.getElementById("timer");
  var difficultyEl = document.getElementById("difficulty");
  var newGameBtn = document.getElementById("new-game");
  var revealBtn = document.getElementById("reveal");

  var MSG = {
    invalid: root.getAttribute("data-msg-invalid") || "Not a valid equation",
    win: root.getAttribute("data-msg-win") || "You solved it!",
    lose: root.getAttribute("data-msg-lose") || "Out of tries. Answer:",
    time: root.getAttribute("data-msg-time") || "Time",
    enter: root.getAttribute("data-msg-enter") || "Enter",
    back: root.getAttribute("data-msg-back") || "Back"
  };

  var state = {
    answer: "",
    guesses: [],
    current: "",
    difficulty: "normal",
    done: false,
    won: false,
    elapsed: 0,
    keySuggerimentos: {}
  };

  var timerId = null;
  var cells = [];

  function randInt(min, max) {
    return Math.floor(Math.random() * (max - min + 1)) + min;
  }

  function applyOp(a, op, b) {
    if (op === "+") return a + b;
    if (op === "-") return a - b;
    if (op === "*") return a * b;
    if (op === "/") {
      if (b === 0 || a % b !== 0) return null;
      return a / b;
    }
    return null;
  }

  function evalExpr(tokens) {
    var vals = [];
    var ops = [];
    for (var i = 0; i < tokens.length; i++) {
      var t = tokens[i];
      if (typeof t === "number") vals.push(t);
      else if (t === "*" || t === "/") {
        var b = tokens[++i];
        if (typeof b !== "number") return null;
        var r = applyOp(vals.pop(), t, b);
        if (r === null || !Number.isInteger(r) || r < 0) return null;
        vals.push(r);
      } else ops.push(t);
    }
    var acc = vals[0];
    var vi = 1;
    for (var j = 0; j < ops.length; j++) {
      acc = applyOp(acc, ops[j], vals[vi++]);
      if (acc === null || !Number.isInteger(acc) || acc < 0) return null;
    }
    return acc;
  }

  function tokenize(eq) {
    var tokens = [];
    var i = 0;
    while (i < eq.length) {
      var ch = eq[i];
      if (ch >= "0" && ch <= "9") {
        var n = 0;
        while (i < eq.length && eq[i] >= "0" && eq[i] <= "9") {
          n = n * 10 + (eq[i].charCodeAt(0) - 48);
          i++;
        }
        tokens.push(n);
      } else if (OPS.indexOf(ch) !== -1 || ch === "=") {
        tokens.push(ch);
        i++;
      } else {
        return null;
      }
    }
    return tokens;
  }

  function isValidEquation(eq) {
    if (!eq || eq.length !== LEN) return false;
    if (!/^[0-9+\-*/=]+$/.test(eq)) return false;
    if ((eq.match(/=/g) || []).length !== 1) return false;
    var parts = eq.split("=");
    if (parts.length !== 2) return false;
    var left = parts[0];
    var right = parts[1];
    if (!left || !right) return false;
    if (!/^[0-9]/.test(left) || !/^[0-9]/.test(right)) return false;
    if (/[+\-*/]{2}/.test(left) || /[+\-*/]$/.test(left)) return false;
    if (/[+\-*/]/.test(right)) return false;
    var leftTok = tokenize(left);
    if (!leftTok || leftTok.length < 1) return false;
    var result = evalExpr(leftTok);
    if (result === null) return false;
    var rightNum = parseInt(right, 10);
    if (String(rightNum) !== right) return false;
    return result === rightNum;
  }

  function padEquation(left, right) {
    var eq = left + "=" + right;
    return eq.length === LEN ? eq : null;
  }

  function generateEasy() {
    for (var attempt = 0; attempt < 200; attempt++) {
      var a = randInt(1, 20);
      var b = randInt(1, 20);
      var op = OPS[randInt(0, 3)];
      var r = applyOp(a, op, b);
      if (r === null || r < 0 || r > 99 || !Number.isInteger(r)) continue;
      var eq = padEquation(String(a) + op + String(b), String(r));
      if (eq && isValidEquation(eq)) return eq;
    }
    return "3+5*2=13";
  }

  function generateNormal() {
    for (var attempt = 0; attempt < 300; attempt++) {
      var a = randInt(1, 30);
      var b = randInt(1, 20);
      var c = randInt(1, 12);
      var op1 = OPS[randInt(0, 3)];
      var op2 = OPS[randInt(0, 3)];
      var mid = applyOp(a, op1, b);
      if (mid === null || mid < 0 || !Number.isInteger(mid)) continue;
      var r = applyOp(mid, op2, c);
      // Prefer left-to-right with * / precedence via evalExpr path
      var left = String(a) + op1 + String(b) + op2 + String(c);
      var toks = tokenize(left);
      if (!toks) continue;
      r = evalExpr(toks);
      if (r === null || r < 0 || r > 99) continue;
      var eq = padEquation(left, String(r));
      if (eq && isValidEquation(eq)) return eq;
    }
    return "8*3+4=28";
  }

  function generateHard() {
    for (var attempt = 0; attempt < 400; attempt++) {
      var a = randInt(1, 40);
      var b = randInt(1, 25);
      var c = randInt(1, 15);
      var op1 = OPS[randInt(0, 3)];
      var op2 = OPS[randInt(0, 3)];
      var left = String(a) + op1 + String(b) + op2 + String(c);
      if (left.length > 6) continue;
      var toks = tokenize(left);
      if (!toks) continue;
      var r = evalExpr(toks);
      if (r === null || r < 0 || r > 200) continue;
      var eq = padEquation(left, String(r));
      if (eq && isValidEquation(eq) && (eq.indexOf("*") !== -1 || eq.indexOf("/") !== -1)) {
        return eq;
      }
    }
    return "12/3*5=20";
  }

  function generateAnswer(diff) {
    if (diff === "easy") return generateEasy();
    if (diff === "hard") return generateHard();
    return generateNormal();
  }

  function scoreGuess(guess, answer) {
    var result = new Array(LEN);
    var rem = {};
    var i;
    for (i = 0; i < LEN; i++) {
      if (guess[i] === answer[i]) {
        result[i] = "correct";
      } else {
        rem[answer[i]] = (rem[answer[i]] || 0) + 1;
        result[i] = null;
      }
    }
    for (i = 0; i < LEN; i++) {
      if (result[i]) continue;
      var ch = guess[i];
      if (rem[ch] > 0) {
        result[i] = "present";
        rem[ch]--;
      } else {
        result[i] = "absent";
      }
    }
    return result;
  }

  function buildBoard() {
    boardEl.innerHTML = "";
    cells = [];
    for (var r = 0; r < MAX_GUESSES; r++) {
      var row = document.createElement("div");
      row.className = "row";
      var rowCells = [];
      for (var c = 0; c < LEN; c++) {
        var cell = document.createElement("div");
        cell.className = "cell";
        row.appendChild(cell);
        rowCells.push(cell);
      }
      boardEl.appendChild(row);
      cells.push(rowCells);
    }
  }

  function buildKeyboard() {
    var rows = [
      ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
      ["+", "-", "*", "/", "="],
      ["Enter", "Back"]
    ];
    var labels = { Enter: MSG.enter, Back: MSG.back };
    keyboardEl.innerHTML = "";
    rows.forEach(function (keys) {
      var row = document.createElement("div");
      row.className = "key-row";
      keys.forEach(function (k) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "key" + (k === "Enter" || k === "Back" ? " wide" : "");
        btn.textContent = labels[k] || k;
        btn.setAttribute("data-key", k);
        btn.addEventListener("click", function () {
          handleKey(k);
        });
        row.appendChild(btn);
      });
      keyboardEl.appendChild(row);
    });
  }

  function paintBoard() {
    var r, c;
    for (r = 0; r < MAX_GUESSES; r++) {
      for (c = 0; c < LEN; c++) {
        var cell = cells[r][c];
        cell.className = "cell";
        cell.textContent = "";
      }
    }
    for (r = 0; r < state.guesses.length; r++) {
      var g = state.guesses[r];
      var marks = scoreGuess(g, state.answer);
      for (c = 0; c < LEN; c++) {
        cells[r][c].textContent = g[c];
        cells[r][c].className = "cell " + marks[c];
      }
    }
    if (!state.done && state.guesses.length < MAX_GUESSES) {
      var cur = state.current;
      var row = state.guesses.length;
      for (c = 0; c < LEN; c++) {
        if (c < cur.length) {
          cells[row][c].textContent = cur[c];
          cells[row][c].classList.add("filled");
        }
      }
    }
    updateKeySuggerimentos();
  }

  function updateKeySuggerimentos() {
    var buttons = keyboardEl.querySelectorAll(".key");
    var rank = { absent: 1, present: 2, correct: 3 };
    buttons.forEach(function (btn) {
      var k = btn.getAttribute("data-key");
      btn.classList.remove("correct", "present", "absent");
      if (state.keySuggerimentos[k]) btn.classList.add(state.keySuggerimentos[k]);
    });
    // recompute from guesses for consistency
    state.keySuggerimentos = {};
    state.guesses.forEach(function (g) {
      var marks = scoreGuess(g, state.answer);
      for (var i = 0; i < LEN; i++) {
        var ch = g[i];
        var m = marks[i];
        if (!state.keySuggerimentos[ch] || rank[m] > rank[state.keySuggerimentos[ch]]) {
          state.keySuggerimentos[ch] = m;
        }
      }
    });
    buttons.forEach(function (btn) {
      var k = btn.getAttribute("data-key");
      btn.classList.remove("correct", "present", "absent");
      if (state.keySuggerimentos[k]) btn.classList.add(state.keySuggerimentos[k]);
    });
  }

  function setStatus(msg) {
    statusEl.textContent = msg || "";
  }

  function updateTimerDisplay() {
    timerEl.textContent = MSG.time + ": " + state.elapsed + "s";
  }

  function startTimer() {
    stopTimer();
    timerId = setInterval(function () {
      if (state.done) return;
      state.elapsed += 1;
      updateTimerDisplay();
      save();
    }, 1000);
  }

  function stopTimer() {
    if (timerId) {
      clearInterval(timerId);
      timerId = null;
    }
  }

  function save() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        answer: state.answer,
        guesses: state.guesses,
        current: state.current,
        difficulty: state.difficulty,
        done: state.done,
        won: state.won,
        elapsed: state.elapsed
      }));
    } catch (e) { /* ignore */ }
  }

  function load() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return false;
      var data = JSON.parse(raw);
      if (!data || !data.answer || data.answer.length !== LEN) return false;
      state.answer = data.answer;
      state.guesses = data.guesses || [];
      state.current = data.current || "";
      state.difficulty = data.difficulty || "normal";
      state.done = !!data.done;
      state.won = !!data.won;
      state.elapsed = data.elapsed || 0;
      difficultyEl.value = state.difficulty;
      return true;
    } catch (e) {
      return false;
    }
  }

  function submitGuess() {
    if (state.done) return;
    if (state.current.length !== LEN) return;
    if (!isValidEquation(state.current)) {
      setStatus(MSG.invalid);
      return;
    }
    var guess = state.current;
    state.guesses.push(guess);
    state.current = "";
    setStatus("");
    if (guess === state.answer) {
      state.done = true;
      state.won = true;
      stopTimer();
      setStatus(MSG.win);
    } else if (state.guesses.length >= MAX_GUESSES) {
      state.done = true;
      state.won = false;
      stopTimer();
      setStatus(MSG.lose + " " + state.answer);
    }
    paintBoard();
    save();
  }

  function handleKey(k) {
    if (state.done && k !== "Enter") return;
    if (k === "Enter") {
      submitGuess();
      return;
    }
    if (k === "Back" || k === "Backspace") {
      state.current = state.current.slice(0, -1);
      setStatus("");
      paintBoard();
      save();
      return;
    }
    if (state.current.length >= LEN) return;
    if (!/^[0-9+\-*/=]$/.test(k)) return;
    state.current += k;
    setStatus("");
    paintBoard();
    save();
  }

  function newGame(forceDiff) {
    state.difficulty = forceDiff || difficultyEl.value || "normal";
    difficultyEl.value = state.difficulty;
    state.answer = generateAnswer(state.difficulty);
    state.guesses = [];
    state.current = "";
    state.done = false;
    state.won = false;
    state.elapsed = 0;
    state.keySuggerimentos = {};
    setStatus("");
    updateTimerDisplay();
    paintBoard();
    save();
    startTimer();
  }

  function reveal() {
    if (state.done && state.won) return;
    state.done = true;
    state.won = false;
    stopTimer();
    setStatus(MSG.lose + " " + state.answer);
    // fill remaining row with answer styling
    var row = Math.min(state.guesses.length, MAX_GUESSES - 1);
    if (state.guesses.indexOf(state.answer) === -1 && state.guesses.length < MAX_GUESSES) {
      state.guesses.push(state.answer);
    }
    paintBoard();
    save();
  }

  newGameBtn.addEventListener("click", function () {
    newGame();
  });
  revealBtn.addEventListener("click", reveal);
  difficultyEl.addEventListener("change", function () {
    newGame(difficultyEl.value);
  });

  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    var key = e.key;
    if (key === "Enter") {
      e.preventDefault();
      handleKey("Enter");
    } else if (key === "Backspace") {
      e.preventDefault();
      handleKey("Back");
    } else if (/^[0-9+\-*/=]$/.test(key)) {
      e.preventDefault();
      handleKey(key);
    } else if (key === "x" || key === "X") {
      e.preventDefault();
      handleKey("*");
    }
  });

  buildBoard();
  buildKeyboard();
  if (load()) {
    updateTimerDisplay();
    paintBoard();
    if (state.done) {
      setStatus(state.won ? MSG.win : MSG.lose + " " + state.answer);
    } else {
      startTimer();
    }
  } else {
    newGame();
  }
})();
