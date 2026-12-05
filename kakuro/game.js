(function () {
  "use strict";

  var STORAGE_KEY = "hub_kakuro_v1";

  /*
   * cells[r][c]:
   *   "B"       solid black
   *   {d,a}     clue: d = down sum, a = across sum (0 if unused)
   *   0         empty playable
   * solution    digits for playable cells
   *
   * Top-row clues use d (column sums). Left-side clues use a (row sums).
   */
  var PUZZLES = {
    easy: [
      {
        id: "e1",
        cells: [
          ["B", { d: 3, a: 0 }, { d: 7, a: 0 }],
          [{ d: 0, a: 4 }, 0, 0],
          [{ d: 0, a: 6 }, 0, 0]
        ],
        solution: [
          [0, 0, 0],
          [0, 1, 3],
          [0, 2, 4]
        ]
      },
      {
        id: "e2",
        cells: [
          ["B", { d: 16, a: 0 }, { d: 9, a: 0 }],
          [{ d: 0, a: 16 }, 0, 0],
          [{ d: 0, a: 9 }, 0, 0]
        ],
        solution: [
          [0, 0, 0],
          [0, 9, 7],
          [0, 7, 2]
        ]
      },
      {
        id: "e3",
        cells: [
          ["B", { d: 6, a: 0 }, { d: 14, a: 0 }, { d: 10, a: 0 }],
          [{ d: 0, a: 11 }, 0, 0, 0],
          [{ d: 0, a: 19 }, 0, 0, 0]
        ],
        solution: [
          [0, 0, 0, 0],
          [0, 2, 5, 4],
          [0, 4, 9, 6]
        ]
      },
      {
        id: "e4",
        cells: [
          ["B", { d: 3, a: 0 }, { d: 17, a: 0 }, { d: 5, a: 0 }],
          [{ d: 0, a: 12 }, 0, 0, 0],
          [{ d: 0, a: 13 }, 0, 0, 0]
        ],
        solution: [
          [0, 0, 0, 0],
          [0, 1, 9, 2],
          [0, 2, 8, 3]
        ]
      }
    ],
    medium: [
      {
        id: "m1",
        cells: [
          ["B", { d: 24, a: 0 }, { d: 15, a: 0 }, { d: 12, a: 0 }],
          [{ d: 0, a: 16 }, 0, 0, 0],
          [{ d: 0, a: 17 }, 0, 0, 0],
          [{ d: 0, a: 18 }, 0, 0, 0]
        ],
        solution: [
          [0, 0, 0, 0],
          [0, 9, 4, 3],
          [0, 8, 5, 4],
          [0, 7, 6, 5]
        ]
      },
      {
        id: "m2",
        cells: [
          ["B", { d: 16, a: 0 }, { d: 24, a: 0 }, { d: 17, a: 0 }],
          [{ d: 0, a: 23 }, 0, 0, 0],
          [{ d: 0, a: 16 }, 0, 0, 0],
          [{ d: 0, a: 18 }, 0, 0, 0]
        ],
        solution: [
          [0, 0, 0, 0],
          [0, 9, 8, 6],
          [0, 5, 9, 2],
          [0, 2, 7, 9]
        ]
      },
      {
        id: "m3",
        cells: [
          ["B", { d: 20, a: 0 }, { d: 11, a: 0 }, { d: 20, a: 0 }, { d: 7, a: 0 }],
          [{ d: 0, a: 17 }, 0, 0, 0, 0],
          [{ d: 0, a: 21 }, 0, 0, 0, 0],
          [{ d: 0, a: 20 }, 0, 0, 0, 0]
        ],
        solution: [
          [0, 0, 0, 0, 0],
          [0, 9, 1, 5, 2],
          [0, 8, 3, 6, 4],
          [0, 3, 7, 9, 1]
        ]
      }
    ],
    hard: [
      {
        id: "h1",
        cells: [
          ["B", { d: 16, a: 0 }, { d: 24, a: 0 }, { d: 17, a: 0 }, { d: 11, a: 0 }],
          [{ d: 0, a: 23 }, 0, 0, 0, 0],
          [{ d: 0, a: 29 }, 0, 0, 0, 0],
          [{ d: 0, a: 16 }, 0, 0, 0, 0]
        ],
        solution: [
          [0, 0, 0, 0, 0],
          [0, 9, 8, 5, 1],
          [0, 5, 9, 8, 7],
          [0, 2, 7, 4, 3]
        ]
      },
      {
        id: "h2",
        cells: [
          ["B", { d: 30, a: 0 }, { d: 16, a: 0 }, { d: 24, a: 0 }, { d: 16, a: 0 }],
          [{ d: 0, a: 23 }, 0, 0, 0, 0],
          [{ d: 0, a: 29 }, 0, 0, 0, 0],
          [{ d: 0, a: 16 }, 0, 0, 0, 0],
          [{ d: 0, a: 18 }, 0, 0, 0, 0]
        ],
        solution: [
          [0, 0, 0, 0, 0],
          [0, 9, 2, 8, 4],
          [0, 8, 5, 9, 7],
          [0, 7, 1, 6, 2],
          [0, 6, 8, 1, 3]
        ]
      },
      {
        id: "h3",
        cells: [
          ["B", "B", { d: 15, a: 0 }, { d: 7, a: 0 }, { d: 12, a: 0 }],
          ["B", { d: 11, a: 16 }, 0, 0, 0],
          [{ d: 0, a: 24 }, 0, 0, 0, 0],
          [{ d: 0, a: 5 }, 0, 0, "B", "B"]
        ],
        solution: [
          [0, 0, 0, 0, 0],
          [0, 0, 9, 2, 5],
          [0, 8, 4, 5, 7],
          [0, 3, 2, 0, 0]
        ]
      }
    ]
  };

  var root = document.getElementById("game-container");
  var boardEl = document.getElementById("board");
  var numpadEl = document.getElementById("numpad");
  var statusEl = document.getElementById("status");
  var timerEl = document.getElementById("timer");
  var difficultyEl = document.getElementById("difficulty");

  var MSG = {
    time: root.getAttribute("data-msg-time") || "Time",
    win: root.getAttribute("data-msg-win") || "Puzzle complete!",
    ok: root.getAttribute("data-msg-ok") || "Looking good",
    errors: root.getAttribute("data-msg-errors") || "Conflicts or wrong sums",
    hintNone: root.getAttribute("data-msg-hint-none") || "No empty cell left"
  };

  var state = {
    difficulty: "medium",
    puzzleId: "",
    cells: null,
    solution: null,
    values: null,
    selected: null,
    elapsed: 0,
    done: false,
    rows: 0,
    cols: 0
  };

  var cellEls = [];
  var timerId = null;
  var usedIds = { easy: [], medium: [], hard: [] };

  function isClue(cell) {
    return cell && typeof cell === "object";
  }

  function isPlayable(cell) {
    return cell === 0;
  }

  function clone2d(arr) {
    return arr.map(function (row) {
      return row.map(function (v) {
        if (v && typeof v === "object") return { d: v.d || 0, a: v.a || 0 };
        return v;
      });
    });
  }

  function emptyValues(rows, cols) {
    var g = [];
    for (var r = 0; r < rows; r++) {
      g[r] = [];
      for (var c = 0; c < cols; c++) g[r][c] = 0;
    }
    return g;
  }

  function getAcrossRun(r, c) {
    var cells = state.cells;
    var start = c;
    while (start > 0 && isPlayable(cells[r][start - 1])) start--;
    var clueC = start - 1;
    if (clueC < 0 || !isClue(cells[r][clueC]) || !cells[r][clueC].a) return null;
    var positions = [];
    for (var cc = start; cc < state.cols && isPlayable(cells[r][cc]); cc++) {
      positions.push([r, cc]);
    }
    return { target: cells[r][clueC].a, positions: positions };
  }

  function getDownRun(r, c) {
    var cells = state.cells;
    var start = r;
    while (start > 0 && isPlayable(cells[start - 1][c])) start--;
    var clueR = start - 1;
    if (clueR < 0 || !isClue(cells[clueR][c]) || !cells[clueR][c].d) return null;
    var positions = [];
    for (var rr = start; rr < state.rows && isPlayable(cells[rr][c]); rr++) {
      positions.push([rr, c]);
    }
    return { target: cells[clueR][c].d, positions: positions };
  }

  function runStatus(run) {
    if (!run || !run.target) return { ok: true, conflict: false, complete: false };
    var sum = 0;
    var filled = 0;
    var seen = {};
    var conflict = false;
    for (var i = 0; i < run.positions.length; i++) {
      var p = run.positions[i];
      var v = state.values[p[0]][p[1]];
      if (v) {
        filled++;
        sum += v;
        if (seen[v]) conflict = true;
        seen[v] = true;
      }
    }
    if (conflict) return { ok: false, conflict: true, complete: false };
    if (filled === run.positions.length) {
      return { ok: sum === run.target, conflict: false, complete: true };
    }
    if (sum >= run.target) return { ok: false, conflict: false, complete: false };
    return { ok: true, conflict: false, complete: false };
  }

  function detailedCellError(r, c) {
    var across = getAcrossRun(r, c);
    var down = getDownRun(r, c);
    var a = runStatus(across);
    var d = runStatus(down);
    if (a.conflict || d.conflict) return true;
    if (a.complete && !a.ok) return true;
    if (d.complete && !d.ok) return true;
    if (across && !a.complete && !a.ok) return true;
    if (down && !d.complete && !d.ok) return true;
    return false;
  }

  function isComplete() {
    for (var r = 0; r < state.rows; r++) {
      for (var c = 0; c < state.cols; c++) {
        if (isPlayable(state.cells[r][c]) && state.values[r][c] !== state.solution[r][c]) {
          return false;
        }
      }
    }
    return true;
  }

  function pickPuzzle(diff) {
    var list = PUZZLES[diff] || PUZZLES.medium;
    var used = usedIds[diff] || [];
    var pool = list.filter(function (p) { return used.indexOf(p.id) === -1; });
    if (!pool.length) {
      usedIds[diff] = [];
      pool = list.slice();
    }
    var pick = pool[Math.floor(Math.random() * pool.length)];
    usedIds[diff].push(pick.id);
    return pick;
  }

  function buildNumpad() {
    numpadEl.innerHTML = "";
    for (var n = 1; n <= 9; n++) {
      (function (val) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.textContent = String(val);
        btn.addEventListener("click", function () { placeNumber(val); });
        numpadEl.appendChild(btn);
      })(n);
    }
  }

  function buildBoard() {
    boardEl.innerHTML = "";
    boardEl.style.gridTemplateColumns = "repeat(" + state.cols + ", auto)";
    cellEls = [];
    for (var r = 0; r < state.rows; r++) {
      cellEls[r] = [];
      for (var c = 0; c < state.cols; c++) {
        var cell = state.cells[r][c];
        var el = document.createElement("div");
        if (cell === "B") {
          el.className = "cell block";
        } else if (isClue(cell)) {
          el.className = "cell clue";
          if (cell.d) {
            var d = document.createElement("span");
            d.className = "clue-down";
            d.textContent = String(cell.d);
            el.appendChild(d);
          }
          if (cell.a) {
            var a = document.createElement("span");
            a.className = "clue-across";
            a.textContent = String(cell.a);
            el.appendChild(a);
          }
        } else {
          el.className = "cell empty";
          el.setAttribute("data-r", String(r));
          el.setAttribute("data-c", String(c));
          el.addEventListener("click", onCellClick);
        }
        boardEl.appendChild(el);
        cellEls[r][c] = el;
      }
    }
  }

  function onCellClick(e) {
    state.selected = {
      r: parseInt(e.currentTarget.getAttribute("data-r"), 10),
      c: parseInt(e.currentTarget.getAttribute("data-c"), 10)
    };
    render();
  }

  function placeNumber(val) {
    if (state.done || !state.selected) return;
    var r = state.selected.r;
    var c = state.selected.c;
    state.values[r][c] = state.values[r][c] === val ? 0 : val;
    setStatus("");
    if (isComplete()) {
      state.done = true;
      stopTimer();
      setStatus(MSG.win);
    }
    render();
    save();
  }

  function erase() {
    if (state.done || !state.selected) return;
    state.values[state.selected.r][state.selected.c] = 0;
    setStatus("");
    render();
    save();
  }

  function hint() {
    if (state.done) return;
    var empties = [];
    for (var r = 0; r < state.rows; r++) {
      for (var c = 0; c < state.cols; c++) {
        if (isPlayable(state.cells[r][c]) && state.values[r][c] !== state.solution[r][c]) {
          empties.push({ r: r, c: c });
        }
      }
    }
    if (!empties.length) {
      setStatus(MSG.hintNone);
      return;
    }
    var pick = empties[Math.floor(Math.random() * empties.length)];
    state.values[pick.r][pick.c] = state.solution[pick.r][pick.c];
    state.selected = pick;
    if (isComplete()) {
      state.done = true;
      stopTimer();
      setStatus(MSG.win);
    } else {
      setStatus("");
    }
    render();
    save();
  }

  function check() {
    var bad = false;
    for (var r = 0; r < state.rows; r++) {
      for (var c = 0; c < state.cols; c++) {
        if (isPlayable(state.cells[r][c]) && state.values[r][c] && detailedCellError(r, c)) {
          bad = true;
        }
      }
    }
    setStatus(bad ? MSG.errors : MSG.ok);
    render();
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
      if (state.elapsed % 5 === 0) save();
    }, 1000);
  }

  function stopTimer() {
    if (timerId) {
      clearInterval(timerId);
      timerId = null;
    }
  }

  function render() {
    for (var r = 0; r < state.rows; r++) {
      for (var c = 0; c < state.cols; c++) {
        if (!isPlayable(state.cells[r][c])) continue;
        var el = cellEls[r][c];
        el.className = "cell empty";
        el.textContent = state.values[r][c] ? String(state.values[r][c]) : "";
        if (state.selected && state.selected.r === r && state.selected.c === c) {
          el.classList.add("selected");
        }
        if (state.values[r][c] && detailedCellError(r, c)) {
          el.classList.add("error");
        } else {
          var across = getAcrossRun(r, c);
          var down = getDownRun(r, c);
          var a = runStatus(across);
          var d = runStatus(down);
          if (state.values[r][c] && (a.complete ? a.ok : true) && (d.complete ? d.ok : true) && (a.complete || d.complete)) {
            el.classList.add("ok-sum");
          }
        }
      }
    }
  }

  function save() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        difficulty: state.difficulty,
        puzzleId: state.puzzleId,
        cells: state.cells,
        solution: state.solution,
        values: state.values,
        elapsed: state.elapsed,
        done: state.done,
        selected: state.selected,
        usedIds: usedIds
      }));
    } catch (e) { /* ignore */ }
  }

  function load() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return false;
      var data = JSON.parse(raw);
      if (!data || !data.cells || !data.solution) return false;
      state.difficulty = data.difficulty || "medium";
      state.puzzleId = data.puzzleId || "";
      state.cells = data.cells;
      state.solution = data.solution;
      state.values = data.values;
      state.elapsed = data.elapsed || 0;
      state.done = !!data.done;
      state.selected = data.selected || null;
      state.rows = state.cells.length;
      state.cols = state.cells[0].length;
      usedIds = data.usedIds || usedIds;
      difficultyEl.value = state.difficulty;
      return true;
    } catch (e) {
      return false;
    }
  }

  function newPuzzle(diff) {
    state.difficulty = diff || difficultyEl.value || "medium";
    difficultyEl.value = state.difficulty;
    var pack = pickPuzzle(state.difficulty);
    state.puzzleId = pack.id;
    state.cells = clone2d(pack.cells);
    state.solution = pack.solution.map(function (row) { return row.slice(); });
    state.rows = state.cells.length;
    state.cols = state.cells[0].length;
    state.values = emptyValues(state.rows, state.cols);
    state.selected = null;
    state.elapsed = 0;
    state.done = false;
    setStatus("");
    buildBoard();
    updateTimerDisplay();
    render();
    save();
    startTimer();
  }

  document.getElementById("btn-new").addEventListener("click", function () { newPuzzle(); });
  document.getElementById("btn-erase").addEventListener("click", erase);
  document.getElementById("btn-hint").addEventListener("click", hint);
  document.getElementById("btn-check").addEventListener("click", check);
  difficultyEl.addEventListener("change", function () { newPuzzle(difficultyEl.value); });

  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key >= "1" && e.key <= "9") {
      e.preventDefault();
      placeNumber(parseInt(e.key, 10));
    } else if (e.key === "Backspace" || e.key === "Delete" || e.key === "0") {
      e.preventDefault();
      erase();
    } else if (state.selected) {
      var map = { ArrowLeft: [0, -1], ArrowRight: [0, 1], ArrowUp: [-1, 0], ArrowDown: [1, 0] };
      var d = map[e.key];
      if (!d) return;
      e.preventDefault();
      var r = state.selected.r + d[0];
      var c = state.selected.c + d[1];
      while (r >= 0 && r < state.rows && c >= 0 && c < state.cols) {
        if (isPlayable(state.cells[r][c])) {
          state.selected = { r: r, c: c };
          render();
          return;
        }
        r += d[0];
        c += d[1];
      }
    }
  });

  buildNumpad();
  if (load()) {
    buildBoard();
    updateTimerDisplay();
    render();
    if (state.done) setStatus(MSG.win);
    else startTimer();
  } else {
    newPuzzle();
  }
})();
