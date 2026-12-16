(function (root) {
  "use strict";

  var ORDINALS = ["1st", "2nd", "3rd", "4th", "5th"];

  function evaluateGuess(guess, answer) {
    guess = String(guess || "").toLowerCase();
    answer = String(answer || "").toLowerCase();
    var n = answer.length;
    var marks = new Array(n);
    var counts = {};
    var i;
    for (i = 0; i < n; i++) {
      var a = answer.charAt(i);
      counts[a] = (counts[a] || 0) + 1;
      marks[i] = "absent";
    }
    for (i = 0; i < n; i++) {
      if (guess.charAt(i) === answer.charAt(i)) {
        marks[i] = "correct";
        counts[guess.charAt(i)] -= 1;
      }
    }
    for (i = 0; i < n; i++) {
      if (marks[i] === "correct") continue;
      var ch = guess.charAt(i);
      if (counts[ch] > 0) {
        marks[i] = "present";
        counts[ch] -= 1;
      }
    }
    return marks;
  }

  function letterCounts(word, marks, kind) {
    var counts = {};
    for (var i = 0; i < word.length; i++) {
      if (kind && marks[i] !== kind && !(kind === "hint" && (marks[i] === "correct" || marks[i] === "present"))) continue;
      var ch = word.charAt(i);
      counts[ch] = (counts[ch] || 0) + 1;
    }
    return counts;
  }

  function hardModeError(guess, history) {
    guess = String(guess || "").toLowerCase();
    history = history || [];
    var greens = {};
    var needed = {};
    var h;
    for (h = 0; h < history.length; h++) {
      var prev = String(history[h].guess || "").toLowerCase();
      var marks = history[h].marks || [];
      var hinted = {};
      for (var i = 0; i < prev.length; i++) {
        if (marks[i] === "correct") greens[i] = prev.charAt(i);
        if (marks[i] === "correct" || marks[i] === "present") {
          var ch = prev.charAt(i);
          hinted[ch] = (hinted[ch] || 0) + 1;
        }
      }
      Object.keys(hinted).forEach(function (ch) {
        needed[ch] = Math.max(needed[ch] || 0, hinted[ch]);
      });
    }
    for (var pos = 0; pos < guess.length; pos++) {
      if (greens[pos] && guess.charAt(pos) !== greens[pos]) {
        return ORDINALS[pos] + " letter must be " + greens[pos].toUpperCase();
      }
    }
    var have = letterCounts(guess);
    var letters = Object.keys(needed).sort();
    for (var k = 0; k < letters.length; k++) {
      var letter = letters[k];
      if ((have[letter] || 0) < needed[letter]) {
        if (needed[letter] > 1) return "Guess must contain " + needed[letter] + " " + letter.toUpperCase() + "s";
        return "Guess must contain " + letter.toUpperCase();
      }
    }
    return "";
  }

  function shareGrid(rows, highContrast) {
    var correct = highContrast ? "🟧" : "🟩";
    var present = highContrast ? "🟦" : "🟨";
    var absent = "⬛";
    return rows
      .map(function (marks) {
        return marks
          .map(function (mark) {
            if (mark === "correct") return correct;
            if (mark === "present") return present;
            return absent;
          })
          .join("");
      })
      .join("\n");
  }

  var api = {
    evaluateGuess: evaluateGuess,
    hardModeError: hardModeError,
    shareGrid: shareGrid
  };

  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.WordleScore = api;
})(typeof window !== "undefined" ? window : globalThis);
