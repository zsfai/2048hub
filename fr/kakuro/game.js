(function () {
  "use strict";

  var STORAGE_KEY = "hub_kakuro_v2";

  /*
   * cells[r][c]:
   *   "B"       solid black
   *   {d,a}     clue: d = down sum, a = across sum (0 if unused)
   *   0         empty playable
   * solution    digits for playable cells
   */
  var PUZZLES = {"easy":[{"id":"e1","cells":[["B",{"d":3,"a":0},{"d":7,"a":0}],[{"d":0,"a":4},0,0],[{"d":0,"a":6},0,0]],"solution":[[0,0,0],[0,1,3],[0,2,4]]},{"id":"e2","cells":[["B",{"d":16,"a":0},{"d":9,"a":0}],[{"d":0,"a":16},0,0],[{"d":0,"a":9},0,0]],"solution":[[0,0,0],[0,9,7],[0,7,2]]},{"id":"e3","cells":[["B",{"d":6,"a":0},{"d":14,"a":0},{"d":10,"a":0}],[{"d":0,"a":11},0,0,0],[{"d":0,"a":19},0,0,0]],"solution":[[0,0,0,0],[0,2,5,4],[0,4,9,6]]},{"id":"e4","cells":[["B",{"d":3,"a":0},{"d":17,"a":0},{"d":5,"a":0}],[{"d":0,"a":12},0,0,0],[{"d":0,"a":13},0,0,0]],"solution":[[0,0,0,0],[0,1,9,2],[0,2,8,3]]},{"id":"e5","cells":[["B","B",{"d":16,"a":0},{"d":12,"a":0}],["B",{"d":7,"a":6},0,0],[{"d":0,"a":22},0,0,0],[{"d":0,"a":7},0,0,"B"]],"solution":[[0,0,0,0],[0,0,2,4],[0,5,9,8],[0,2,5,0]]},{"id":"e6","cells":[["B",{"d":23,"a":0},{"d":11,"a":0},{"d":5,"a":0}],[{"d":0,"a":16},0,0,0],[{"d":0,"a":15},0,0,0],[{"d":0,"a":8},0,0,"B"]],"solution":[[0,0,0,0],[0,9,5,2],[0,8,4,3],[0,6,2,0]]},{"id":"e7","cells":[["B",{"d":8,"a":0},{"d":14,"a":0},{"d":18,"a":0}],[{"d":0,"a":7},0,0,0],[{"d":0,"a":14},0,0,0],[{"d":0,"a":19},0,0,0]],"solution":[[0,0,0,0],[0,1,2,4],[0,3,5,6],[0,4,7,8]]},{"id":"e8","cells":[["B","B",{"d":14,"a":0},{"d":15,"a":0}],["B",{"d":7,"a":7},0,0],[{"d":0,"a":20},0,0,0],[{"d":0,"a":9},0,0,"B"]],"solution":[[0,0,0,0],[0,0,1,6],[0,3,8,9],[0,4,5,0]]}],"medium":[{"id":"m1","cells":[["B",{"d":24,"a":0},{"d":15,"a":0},{"d":12,"a":0}],[{"d":0,"a":16},0,0,0],[{"d":0,"a":17},0,0,0],[{"d":0,"a":18},0,0,0]],"solution":[[0,0,0,0],[0,9,4,3],[0,8,5,4],[0,7,6,5]]},{"id":"m2","cells":[["B","B",{"d":16,"a":0},{"d":24,"a":0},{"d":9,"a":0}],["B",{"d":11,"a":16},0,0,0],[{"d":0,"a":23},0,0,0,0],[{"d":0,"a":16},0,0,0,"B"],[{"d":0,"a":5},0,0,"B","B"]],"solution":[[0,0,0,0,0],[0,0,1,9,6],[0,8,5,7,3],[0,2,6,8,0],[0,1,4,0,0]]},{"id":"m3","cells":[["B",{"d":16,"a":0},{"d":24,"a":0},{"d":17,"a":0},{"d":11,"a":0}],[{"d":0,"a":23},0,0,0,0],[{"d":0,"a":29},0,0,0,0],[{"d":0,"a":16},0,0,0,0]],"solution":[[0,0,0,0,0],[0,9,8,5,1],[0,5,9,8,7],[0,2,7,4,3]]},{"id":"m4","cells":[["B",{"d":20,"a":0},{"d":11,"a":0},{"d":20,"a":0},{"d":7,"a":0}],[{"d":0,"a":17},0,0,0,0],[{"d":0,"a":21},0,0,0,0],[{"d":0,"a":20},0,0,0,0]],"solution":[[0,0,0,0,0],[0,9,1,5,2],[0,8,3,6,4],[0,3,7,9,1]]},{"id":"m5","cells":[["B",{"d":13,"a":0},{"d":26,"a":0},{"d":6,"a":0},{"d":22,"a":0}],[{"d":0,"a":21},0,0,0,0],[{"d":0,"a":22},0,0,0,0],[{"d":0,"a":21},0,0,0,0],[{"d":0,"a":3},0,0,"B","B"]],"solution":[[0,0,0,0,0],[0,3,8,1,9],[0,4,9,2,7],[0,5,7,3,6],[0,1,2,0,0]]},{"id":"m6","cells":[["B","B",{"d":15,"a":0},{"d":7,"a":0},{"d":12,"a":0}],["B",{"d":11,"a":16},0,0,0],[{"d":0,"a":24},0,0,0,0],[{"d":0,"a":5},0,0,"B","B"]],"solution":[[0,0,0,0,0],[0,0,9,2,5],[0,8,4,5,7],[0,3,2,0,0]]},{"id":"m7","cells":[["B",{"d":30,"a":0},{"d":16,"a":0},{"d":24,"a":0},{"d":16,"a":0}],[{"d":0,"a":23},0,0,0,0],[{"d":0,"a":29},0,0,0,0],[{"d":0,"a":16},0,0,0,0],[{"d":0,"a":18},0,0,0,0]],"solution":[[0,0,0,0,0],[0,9,2,8,4],[0,8,5,9,7],[0,7,1,6,2],[0,6,8,1,3]]},{"id":"m8","cells":[["B","B",{"d":16,"a":0},{"d":22,"a":0},{"d":11,"a":0},{"d":15,"a":0}],["B",{"d":14,"a":21},0,0,0,0],[{"d":0,"a":29},0,0,0,0,0],[{"d":0,"a":20},0,0,0,0,"B"],[{"d":0,"a":8},0,0,0,"B","B"]],"solution":[[0,0,0,0,0,0],[0,0,3,8,1,9],[0,9,5,7,2,6],[0,4,6,2,8,0],[0,1,2,5,0,0]]}],"hard":[{"id":"h1","cells":[["B",{"d":30,"a":0},{"d":16,"a":0},{"d":24,"a":0},{"d":16,"a":0}],[{"d":0,"a":23},0,0,0,0],[{"d":0,"a":29},0,0,0,0],[{"d":0,"a":16},0,0,0,0],[{"d":0,"a":18},0,0,0,0]],"solution":[[0,0,0,0,0],[0,9,2,8,4],[0,8,5,9,7],[0,7,1,6,2],[0,6,8,1,3]]},{"id":"h2","cells":[["B",{"d":20,"a":0},{"d":25,"a":0},{"d":20,"a":0},{"d":11,"a":0},{"d":15,"a":0}],[{"d":0,"a":30},0,0,0,0,0],[{"d":0,"a":31},0,0,0,0,0],[{"d":0,"a":22},0,0,0,0,0],[{"d":0,"a":8},0,0,0,"B","B"]],"solution":[[0,0,0,0,0,0],[0,9,8,5,1,7],[0,5,9,8,7,2],[0,2,7,4,3,6],[0,4,1,3,0,0]]},{"id":"h3","cells":[["B","B",{"d":23,"a":0},{"d":12,"a":0},{"d":21,"a":0},{"d":11,"a":0}],["B",{"d":14,"a":24},0,0,0,0],[{"d":0,"a":25},0,0,0,0,0],[{"d":0,"a":21},0,0,0,0,0],[{"d":0,"a":7},0,0,0,"B","B"],[{"d":0,"a":4},0,0,"B","B","B"]],"solution":[[0,0,0,0,0,0],[0,0,9,2,5,8],[0,8,4,5,7,1],[0,3,6,1,9,2],[0,2,1,4,0,0],[0,1,3,0,0,0]]},{"id":"h4","cells":[["B",{"d":19,"a":0},{"d":24,"a":0},{"d":19,"a":0},{"d":25,"a":0},{"d":16,"a":0}],[{"d":0,"a":26},0,0,0,0,0],[{"d":0,"a":29},0,0,0,0,0],[{"d":0,"a":25},0,0,0,0,0],[{"d":0,"a":23},0,0,0,0,0]],"solution":[[0,0,0,0,0,0],[0,1,9,5,8,3],[0,6,8,4,9,2],[0,8,2,9,1,5],[0,4,5,1,7,6]]},{"id":"h5","cells":[["B","B",{"d":24,"a":0},{"d":24,"a":0},{"d":18,"a":0},{"d":18,"a":0},{"d":11,"a":0}],["B",{"d":21,"a":24},0,0,0,0,0],[{"d":0,"a":31},0,0,0,0,0,0],[{"d":0,"a":32},0,0,0,0,0,0],[{"d":0,"a":16},0,0,0,0,"B","B"],[{"d":0,"a":13},0,0,0,"B","B","B"]],"solution":[[0,0,0,0,0,0,0],[0,0,2,9,4,8,1],[0,9,5,7,1,6,3],[0,8,6,2,5,4,7],[0,3,4,1,8,0,0],[0,1,7,5,0,0,0]]},{"id":"h6","cells":[["B",{"d":17,"a":0},{"d":22,"a":0},{"d":21,"a":0},{"d":26,"a":0},{"d":19,"a":0}],[{"d":0,"a":28},0,0,0,0,0],[{"d":0,"a":25},0,0,0,0,0],["B",{"d":12,"a":24},0,0,0,0],[{"d":0,"a":21},0,0,0,0,0],[{"d":0,"a":19},0,0,0,0,"B"]],"solution":[[0,0,0,0,0,0],[0,9,1,8,4,6],[0,8,5,2,7,3],[0,0,9,6,1,8],[0,7,3,4,5,2],[0,5,4,1,9,0]]}],"expert":[{"id":"x1","cells":[["B",{"d":30,"a":0},{"d":29,"a":0},{"d":16,"a":0},{"d":27,"a":0},{"d":23,"a":0},{"d":29,"a":0}],[{"d":0,"a":32},0,0,0,0,0,0],[{"d":0,"a":34},0,0,0,0,0,0],[{"d":0,"a":31},0,0,0,0,0,0],[{"d":0,"a":28},0,0,0,0,0,0],[{"d":0,"a":29},0,0,0,0,0,0]],"solution":[[0,0,0,0,0,0,0],[0,9,8,1,5,2,7],[0,5,9,2,8,4,6],[0,8,1,6,4,9,3],[0,2,7,4,9,1,5],[0,6,4,3,1,7,8]]},{"id":"x2","cells":[["B","B",{"d":28,"a":0},{"d":27,"a":0},{"d":25,"a":0},{"d":17,"a":0},{"d":19,"a":0}],["B",{"d":23,"a":25},0,0,0,0,0],[{"d":0,"a":31},0,0,0,0,0,0],[{"d":0,"a":31},0,0,0,0,0,0],[{"d":0,"a":29},0,0,0,0,0,0],[{"d":0,"a":15},0,0,0,0,"B","B"],[{"d":0,"a":8},0,0,0,"B","B","B"]],"solution":[[0,0,0,0,0,0,0],[0,0,9,2,8,1,5],[0,8,5,7,1,6,4],[0,9,6,1,4,3,8],[0,3,4,8,5,7,2],[0,2,1,5,7,0,0],[0,1,3,4,0,0,0]]},{"id":"x3","cells":[["B","B",{"d":21,"a":0},{"d":32,"a":0},{"d":22,"a":0},{"d":29,"a":0},{"d":18,"a":0},{"d":17,"a":0}],["B",{"d":24,"a":29},0,0,0,0,0,0],[{"d":0,"a":33},0,0,0,0,0,0,0],[{"d":0,"a":33},0,0,0,0,0,0,0],[{"d":0,"a":33},0,0,0,0,0,0,0],[{"d":0,"a":25},0,0,0,0,0,"B","B"],[{"d":0,"a":10},0,0,0,0,"B","B","B"]],"solution":[[0,0,0,0,0,0,0,0],[0,0,1,9,5,8,2,4],[0,9,5,7,2,1,6,3],[0,8,6,2,4,5,7,1],[0,4,2,8,1,6,3,9],[0,1,3,5,7,9,0,0],[0,2,4,1,3,0,0,0]]},{"id":"x4","cells":[["B",{"d":17,"a":0},{"d":28,"a":0},{"d":24,"a":0},{"d":34,"a":0},{"d":26,"a":0},{"d":20,"a":0}],[{"d":0,"a":30},0,0,0,0,0,0],[{"d":0,"a":26},0,0,0,0,0,0],["B",{"d":14,"a":29},0,0,0,0,0],[{"d":0,"a":30},0,0,0,0,0,0],[{"d":0,"a":29},0,0,0,0,0,0],[{"d":0,"a":19},0,0,0,0,"B","B"]],"solution":[[0,0,0,0,0,0,0],[0,9,1,8,4,6,2],[0,8,5,2,7,3,1],[0,0,9,6,1,8,5],[0,7,3,4,5,2,9],[0,5,4,1,9,7,3],[0,2,6,3,8,0,0]]},{"id":"x5","cells":[["B",{"d":21,"a":0},{"d":27,"a":0},{"d":25,"a":0},{"d":29,"a":0},{"d":24,"a":0},{"d":27,"a":0},{"d":18,"a":0}],[{"d":0,"a":34},0,0,0,0,0,0,0],[{"d":0,"a":35},0,0,0,0,0,0,0],[{"d":0,"a":36},0,0,0,0,0,0,0],[{"d":0,"a":35},0,0,0,0,0,0,0],[{"d":0,"a":31},0,0,0,0,0,0,0]],"solution":[[0,0,0,0,0,0,0,0],[0,1,9,5,8,3,6,2],[0,6,8,4,9,2,1,5],[0,8,2,9,1,5,4,7],[0,4,5,1,7,6,9,3],[0,2,3,6,4,8,7,1]]},{"id":"x6","cells":[["B","B",{"d":28,"a":0},{"d":26,"a":0},{"d":27,"a":0},{"d":26,"a":0},{"d":30,"a":0}],["B",{"d":17,"a":26},0,0,0,0,0],[{"d":0,"a":33},0,0,0,0,0,0],[{"d":0,"a":28},0,0,0,0,0,0],["B",{"d":6,"a":26},0,0,0,0,0],[{"d":0,"a":25},0,0,0,0,0,0],[{"d":0,"a":22},0,0,0,0,0,"B"]],"solution":[[0,0,0,0,0,0,0],[0,0,3,8,1,9,5],[0,9,5,7,2,6,4],[0,8,6,2,4,1,7],[0,0,9,1,5,3,8],[0,4,1,5,7,2,6],[0,2,4,3,8,5,0]]}]};

  var root = document.getElementById("game-container");
  var boardEl = document.getElementById("board");
  var numpadEl = document.getElementById("numpad");
  var statusEl = document.getElementById("status");
  var timerEl = document.getElementById("timer");
  var difficultyEl = document.getElementById("difficulty");
  var notesBtn = document.getElementById("btn-notes");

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
    notes: null,
    notesMode: false,
    selected: null,
    elapsed: 0,
    done: false,
    rows: 0,
    cols: 0,
    undo: []
  };

  var cellEls = [];
  var timerId = null;
  var usedIds = { easy: [], medium: [], hard: [], expert: [] };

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

  function emptyNotes(rows, cols) {
    var g = [];
    for (var r = 0; r < rows; r++) {
      g[r] = [];
      for (var c = 0; c < cols; c++) g[r][c] = {};
    }
    return g;
  }

  function cloneNotes(notes) {
    return notes.map(function (row) {
      return row.map(function (o) {
        var n = {};
        Object.keys(o).forEach(function (k) { n[k] = true; });
        return n;
      });
    });
  }

  function noteKey(r, c) {
    return r + "," + c;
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

  function pushSnapshot() {
    state.undo.push({
      values: state.values.map(function (row) { return row.slice(); }),
      notes: cloneNotes(state.notes)
    });
    if (state.undo.length > 50) state.undo.shift();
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
    boardEl.style.gridTemplateColumns = "repeat(" + state.cols + ", minmax(0, 1fr))";
    boardEl.style.setProperty("--cols", String(state.cols));
    boardEl.setAttribute("data-cols", String(state.cols));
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
    pushSnapshot();
    if (state.notesMode) {
      if (state.values[r][c]) state.values[r][c] = 0;
      if (state.notes[r][c][val]) delete state.notes[r][c][val];
      else state.notes[r][c][val] = true;
    } else {
      state.notes[r][c] = {};
      state.values[r][c] = state.values[r][c] === val ? 0 : val;
    }
    setStatus("");
    if (!state.notesMode && isComplete()) {
      state.done = true;
      stopTimer();
      setStatus(MSG.win);
    }
    render();
    save();
  }

  function erase() {
    if (state.done || !state.selected) return;
    var r = state.selected.r;
    var c = state.selected.c;
    if (!state.values[r][c] && !Object.keys(state.notes[r][c]).length) return;
    pushSnapshot();
    state.values[r][c] = 0;
    state.notes[r][c] = {};
    setStatus("");
    render();
    save();
  }

  function undo() {
    if (!state.undo.length) return;
    var prev = state.undo.pop();
    state.values = prev.values;
    state.notes = prev.notes;
    state.done = isComplete();
    if (state.done) {
      stopTimer();
      setStatus(MSG.win);
    } else {
      setStatus("");
      if (!timerId) startTimer();
    }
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
    pushSnapshot();
    state.values[pick.r][pick.c] = state.solution[pick.r][pick.c];
    state.notes[pick.r][pick.c] = {};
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

  function highlightPeers(r, c) {
    var across = getAcrossRun(r, c);
    var down = getDownRun(r, c);
    var set = {};
    function add(run) {
      if (!run) return;
      for (var i = 0; i < run.positions.length; i++) {
        set[noteKey(run.positions[i][0], run.positions[i][1])] = true;
      }
    }
    add(across);
    add(down);
    return set;
  }

  function render() {
    var peers = state.selected ? highlightPeers(state.selected.r, state.selected.c) : {};
    var selVal = state.selected ? state.values[state.selected.r][state.selected.c] : 0;

    for (var r = 0; r < state.rows; r++) {
      for (var c = 0; c < state.cols; c++) {
        if (!isPlayable(state.cells[r][c])) continue;
        var el = cellEls[r][c];
        el.className = "cell empty";
        el.innerHTML = "";

        if (state.selected && state.selected.r === r && state.selected.c === c) {
          el.classList.add("selected");
        } else if (peers[noteKey(r, c)]) {
          el.classList.add("peer");
        }
        if (selVal && state.values[r][c] === selVal) {
          el.classList.add("same");
        }

        if (state.values[r][c]) {
          el.textContent = String(state.values[r][c]);
          if (detailedCellError(r, c)) {
            el.classList.add("error");
          } else {
            var across = getAcrossRun(r, c);
            var down = getDownRun(r, c);
            var a = runStatus(across);
            var d = runStatus(down);
            if ((a.complete ? a.ok : true) && (d.complete ? d.ok : true) && (a.complete || d.complete)) {
              el.classList.add("ok-sum");
            }
          }
        } else {
          var keys = Object.keys(state.notes[r][c]).map(Number).sort();
          if (keys.length) {
            var wrap = document.createElement("div");
            wrap.className = "notes";
            for (var n = 1; n <= 9; n++) {
              var span = document.createElement("span");
              span.textContent = state.notes[r][c][n] ? String(n) : "";
              wrap.appendChild(span);
            }
            el.appendChild(wrap);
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
        notes: state.notes,
        notesMode: state.notesMode,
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
      state.rows = state.cells.length;
      state.cols = state.cells[0].length;
      state.notes = data.notes || emptyNotes(state.rows, state.cols);
      state.notesMode = !!data.notesMode;
      state.elapsed = data.elapsed || 0;
      state.done = !!data.done;
      state.selected = data.selected || null;
      state.undo = [];
      usedIds = data.usedIds || usedIds;
      if (!usedIds.expert) usedIds.expert = [];
      difficultyEl.value = state.difficulty;
      notesBtn.setAttribute("aria-pressed", state.notesMode ? "true" : "false");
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
    state.notes = emptyNotes(state.rows, state.cols);
    state.selected = null;
    state.elapsed = 0;
    state.done = false;
    state.undo = [];
    setStatus("");
    buildBoard();
    updateTimerDisplay();
    render();
    save();
    startTimer();
  }

  document.getElementById("btn-new").addEventListener("click", function () { newPuzzle(); });
  document.getElementById("btn-erase").addEventListener("click", erase);
  document.getElementById("btn-undo").addEventListener("click", undo);
  document.getElementById("btn-hint").addEventListener("click", hint);
  document.getElementById("btn-check").addEventListener("click", check);
  notesBtn.addEventListener("click", function () {
    state.notesMode = !state.notesMode;
    notesBtn.setAttribute("aria-pressed", state.notesMode ? "true" : "false");
    save();
  });
  difficultyEl.addEventListener("change", function () { newPuzzle(difficultyEl.value); });

  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key >= "1" && e.key <= "9") {
      e.preventDefault();
      placeNumber(parseInt(e.key, 10));
    } else if (e.key === "Backspace" || e.key === "Delete" || e.key === "0") {
      e.preventDefault();
      erase();
    } else if (e.key === "n" || e.key === "N") {
      e.preventDefault();
      notesBtn.click();
    } else if (e.key === "z" || e.key === "Z") {
      e.preventDefault();
      undo();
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
