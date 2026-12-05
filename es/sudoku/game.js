(function () {
  "use strict";

  var N = 9;
  var STORAGE_KEY = "hub_sudoku_v1";
  var REMOVE = { easy: 38, medium: 48, hard: 56 };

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
    errors: root.getAttribute("data-msg-errors") || "Conflicts found",
    hintNone: root.getAttribute("data-msg-hint-none") || "No empty cell left"
  };

  var state = {
    solution: null,
    given: null,
    grid: null,
    notes: null,
    selected: -1,
    notesMode: false,
    difficulty: "medium",
    elapsed: 0,
    done: false,
    undo: []
  };

  var cells = [];
  var timerId = null;

  function emptyGrid() {
    var g = [];
    for (var i = 0; i < 81; i++) g.push(0);
    return g;
  }

  function emptyNotes() {
    var n = [];
    for (var i = 0; i < 81; i++) n.push({});
    return n;
  }

  function shuffle(arr) {
    for (var i = arr.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = arr[i];
      arr[i] = arr[j];
      arr[j] = t;
    }
    return arr;
  }

  function copyGrid(g) {
    return g.slice();
  }

  function rowOf(i) { return (i / 9) | 0; }
  function colOf(i) { return i % 9; }
  function boxOf(i) {
    var r = rowOf(i);
    var c = colOf(i);
    return ((r / 3) | 0) * 3 + ((c / 3) | 0);
  }

  function isSafe(grid, idx, val) {
    var r = rowOf(idx);
    var c = colOf(idx);
    var br = ((r / 3) | 0) * 3;
    var bc = ((c / 3) | 0) * 3;
    var i, rr, cc;
    for (i = 0; i < 9; i++) {
      if (grid[r * 9 + i] === val) return false;
      if (grid[i * 9 + c] === val) return false;
    }
    for (rr = 0; rr < 3; rr++) {
      for (cc = 0; cc < 3; cc++) {
        if (grid[(br + rr) * 9 + (bc + cc)] === val) return false;
      }
    }
    return true;
  }

  function findEmpty(grid) {
    for (var i = 0; i < 81; i++) if (grid[i] === 0) return i;
    return -1;
  }

  function solve(grid) {
    var idx = findEmpty(grid);
    if (idx === -1) return true;
    var nums = shuffle([1, 2, 3, 4, 5, 6, 7, 8, 9]);
    for (var n = 0; n < nums.length; n++) {
      var v = nums[n];
      if (isSafe(grid, idx, v)) {
        grid[idx] = v;
        if (solve(grid)) return true;
        grid[idx] = 0;
      }
    }
    return false;
  }

  function countSolutions(grid, limit) {
    var count = 0;
    function dfs() {
      if (count >= limit) return;
      var idx = findEmpty(grid);
      if (idx === -1) {
        count++;
        return;
      }
      for (var v = 1; v <= 9; v++) {
        if (isSafe(grid, idx, v)) {
          grid[idx] = v;
          dfs();
          grid[idx] = 0;
          if (count >= limit) return;
        }
      }
    }
    dfs();
    return count;
  }

  function generatePuzzle(diff) {
    var solution = emptyGrid();
    // seed diagonal boxes for faster fill
    for (var b = 0; b < 3; b++) {
      var nums = shuffle([1, 2, 3, 4, 5, 6, 7, 8, 9]);
      var k = 0;
      for (var r = 0; r < 3; r++) {
        for (var c = 0; c < 3; c++) {
          solution[(b * 3 + r) * 9 + (b * 3 + c)] = nums[k++];
        }
      }
    }
    solve(solution);
    var puzzle = copyGrid(solution);
    var positions = shuffle([]);
    for (var i = 0; i < 81; i++) positions.push(i);
    shuffle(positions);
    var removeTarget = REMOVE[diff] || REMOVE.medium;
    var removed = 0;
    for (var p = 0; p < positions.length && removed < removeTarget; p++) {
      var idx = positions[p];
      if (puzzle[idx] === 0) continue;
      var backup = puzzle[idx];
      puzzle[idx] = 0;
      var test = copyGrid(puzzle);
      if (countSolutions(test, 2) !== 1) {
        puzzle[idx] = backup;
      } else {
        removed++;
      }
    }
    return { solution: solution, puzzle: puzzle };
  }

  function buildBoard() {
    boardEl.innerHTML = "";
    cells = [];
    for (var i = 0; i < 81; i++) {
      var cell = document.createElement("div");
      cell.className = "cell";
      cell.setAttribute("role", "gridcell");
      cell.setAttribute("data-idx", String(i));
      cell.tabIndex = 0;
      cell.addEventListener("click", onCellClick);
      boardEl.appendChild(cell);
      cells.push(cell);
    }
  }

  function buildNumpad() {
    numpadEl.innerHTML = "";
    for (var n = 1; n <= 9; n++) {
      (function (val) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.textContent = String(val);
        btn.addEventListener("click", function () {
          placeNumber(val);
        });
        numpadEl.appendChild(btn);
      })(n);
    }
  }

  function onCellClick(e) {
    var idx = parseInt(e.currentTarget.getAttribute("data-idx"), 10);
    state.selected = idx;
    render();
  }

  function conflictsAt(idx) {
    var val = state.grid[idx];
    if (!val) return false;
    var r = rowOf(idx);
    var c = colOf(idx);
    var i;
    for (i = 0; i < 9; i++) {
      var ri = r * 9 + i;
      var ci = i * 9 + c;
      if (ri !== idx && state.grid[ri] === val) return true;
      if (ci !== idx && state.grid[ci] === val) return true;
    }
    var br = ((r / 3) | 0) * 3;
    var bc = ((c / 3) | 0) * 3;
    for (var rr = 0; rr < 3; rr++) {
      for (var cc = 0; cc < 3; cc++) {
        var bi = (br + rr) * 9 + (bc + cc);
        if (bi !== idx && state.grid[bi] === val) return true;
      }
    }
    return false;
  }

  function isComplete() {
    for (var i = 0; i < 81; i++) {
      if (state.grid[i] !== state.solution[i]) return false;
    }
    return true;
  }

  function pushDeshacer() {
    state.undo.push({
      grid: copyGrid(state.grid),
      notes: state.notes.map(function (o) {
        var n = {};
        Object.keys(o).forEach(function (k) { n[k] = true; });
        return n;
      })
    });
    if (state.undo.length > 40) state.undo.shift();
  }

  function placeNumber(val) {
    if (state.done || state.selected < 0) return;
    var idx = state.selected;
    if (state.given[idx]) return;
    pushDeshacer();
    if (state.notesMode) {
      if (state.grid[idx]) state.grid[idx] = 0;
      if (state.notes[idx][val]) delete state.notes[idx][val];
      else state.notes[idx][val] = true;
    } else {
      state.notes[idx] = {};
      state.grid[idx] = state.grid[idx] === val ? 0 : val;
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
    if (state.done || state.selected < 0) return;
    var idx = state.selected;
    if (state.given[idx]) return;
    pushDeshacer();
    state.grid[idx] = 0;
    state.notes[idx] = {};
    render();
    save();
  }

  function undo() {
    if (!state.undo.length) return;
    var prev = state.undo.pop();
    state.grid = prev.grid;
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
    for (var i = 0; i < 81; i++) {
      if (!state.given[i] && state.grid[i] !== state.solution[i]) empties.push(i);
    }
    if (!empties.length) {
      setStatus(MSG.hintNone);
      return;
    }
    var idx = empties[Math.floor(Math.random() * empties.length)];
    pushDeshacer();
    state.grid[idx] = state.solution[idx];
    state.notes[idx] = {};
    state.selected = idx;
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
    for (var i = 0; i < 81; i++) {
      if (state.grid[i] && conflictsAt(i)) {
        bad = true;
        break;
      }
    }
    setStatus(bad ? MSG.errors : MSG.ok);
    render(true);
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

  function render(showComprobar) {
    var sel = state.selected;
    var selVal = sel >= 0 ? state.grid[sel] : 0;
    var selR = sel >= 0 ? rowOf(sel) : -1;
    var selC = sel >= 0 ? colOf(sel) : -1;
    var selB = sel >= 0 ? boxOf(sel) : -1;

    for (var i = 0; i < 81; i++) {
      var cell = cells[i];
      cell.className = "cell";
      cell.innerHTML = "";
      var given = !!state.given[i];
      var val = state.grid[i];
      if (given) cell.classList.add("given");
      else if (val) cell.classList.add("user");

      if (sel >= 0) {
        if (i === sel) cell.classList.add("selected");
        else if (rowOf(i) === selR || colOf(i) === selC || boxOf(i) === selB) {
          cell.classList.add("peer");
        }
      }
      if (selVal && val === selVal) cell.classList.add("same");
      if ((showComprobar || true) && val && conflictsAt(i)) cell.classList.add("error");

      if (val) {
        cell.textContent = String(val);
      } else {
        var noteKeys = Object.keys(state.notes[i]).map(Number).sort();
        if (noteKeys.length) {
          var wrap = document.createElement("div");
          wrap.className = "notes";
          for (var n = 1; n <= 9; n++) {
            var span = document.createElement("span");
            span.textContent = state.notes[i][n] ? String(n) : "";
            wrap.appendChild(span);
          }
          cell.appendChild(wrap);
        }
      }
    }
  }

  function save() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        solution: state.solution,
        given: state.given,
        grid: state.grid,
        notes: state.notes,
        difficulty: state.difficulty,
        elapsed: state.elapsed,
        done: state.done,
        selected: state.selected,
        notesMode: state.notesMode
      }));
    } catch (e) { /* ignore */ }
  }

  function load() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return false;
      var data = JSON.parse(raw);
      if (!data || !data.solution || data.solution.length !== 81) return false;
      state.solution = data.solution;
      state.given = data.given;
      state.grid = data.grid;
      state.notes = data.notes || emptyNotes();
      state.difficulty = data.difficulty || "medium";
      state.elapsed = data.elapsed || 0;
      state.done = !!data.done;
      state.selected = typeof data.selected === "number" ? data.selected : -1;
      state.notesMode = !!data.notesMode;
      state.undo = [];
      difficultyEl.value = state.difficulty;
      document.getElementById("btn-notes").setAttribute("aria-pressed", state.notesMode ? "true" : "false");
      return true;
    } catch (e) {
      return false;
    }
  }

  function newGame(diff) {
    state.difficulty = diff || difficultyEl.value || "medium";
    difficultyEl.value = state.difficulty;
    var pack = generatePuzzle(state.difficulty);
    state.solution = pack.solution;
    state.given = pack.puzzle.map(function (v) { return v !== 0; });
    state.grid = copyGrid(pack.puzzle);
    state.notes = emptyNotes();
    state.selected = -1;
    state.elapsed = 0;
    state.done = false;
    state.undo = [];
    setStatus("");
    updateTimerDisplay();
    render();
    save();
    startTimer();
  }

  document.getElementById("btn-new").addEventListener("click", function () {
    newGame();
  });
  document.getElementById("btn-erase").addEventListener("click", erase);
  document.getElementById("btn-undo").addEventListener("click", undo);
  document.getElementById("btn-hint").addEventListener("click", hint);
  document.getElementById("btn-check").addEventListener("click", check);
  document.getElementById("btn-notes").addEventListener("click", function () {
    state.notesMode = !state.notesMode;
    this.setAttribute("aria-pressed", state.notesMode ? "true" : "false");
    save();
  });
  difficultyEl.addEventListener("change", function () {
    newGame(difficultyEl.value);
  });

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
      document.getElementById("btn-notes").click();
    } else if (e.key === "z" && !e.shiftKey) {
      // plain z undo
    } else if (state.selected >= 0) {
      var move = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -9, ArrowDown: 9 }[e.key];
      if (move) {
        e.preventDefault();
        var next = state.selected + move;
        if (next >= 0 && next < 81) {
          if (move === -1 && colOf(state.selected) === 0) return;
          if (move === 1 && colOf(state.selected) === 8) return;
          state.selected = next;
          render();
        }
      }
    }
  });

  buildBoard();
  buildNumpad();
  if (load()) {
    updateTimerDisplay();
    render();
    if (state.done) setStatus(MSG.win);
    else startTimer();
  } else {
    newGame();
  }
})();
