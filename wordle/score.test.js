const score = require("./score.js");

function assertEqual(actual, expected, label) {
  const a = JSON.stringify(actual);
  const b = JSON.stringify(expected);
  if (a !== b) {
    throw new Error(label + "\n  expected " + b + "\n  actual   " + a);
  }
}

function marks(guess, answer) {
  return score.evaluateGuess(guess, answer);
}

// Duplicate letters: greens claim first, leftover copies become yellow only while counts remain.
assertEqual(
  marks("babes", "abbey"),
  ["present", "present", "correct", "correct", "absent"],
  "BABES / ABBEY"
);
assertEqual(
  marks("allee", "apple"),
  ["correct", "present", "absent", "absent", "correct"],
  "ALLEE / APPLE green E consumes the only E"
);
assertEqual(
  marks("eerie", "there"),
  ["present", "absent", "present", "absent", "correct"],
  "EERIE / THERE"
);
assertEqual(
  marks("speed", "spied"),
  ["correct", "correct", "absent", "correct", "correct"],
  "SPEED / SPIED green E leaves the other E gray"
);
assertEqual(
  marks("sassy", "assay"),
  ["present", "present", "correct", "absent", "correct"],
  "SASSY / ASSAY"
);
assertEqual(marks("crane", "crane"), ["correct", "correct", "correct", "correct", "correct"], "exact match");
assertEqual(marks("ghost", "crane"), ["absent", "absent", "absent", "absent", "absent"], "no overlap");

const history = [{ guess: "crane", marks: marks("crane", "cider") }];
assertEqual(score.hardModeError("slate", history), "1st letter must be C", "green lock");
assertEqual(score.hardModeError("cider", history), "", "hard mode accepts a following guess");
assertEqual(
  score.hardModeError("civic", history),
  "Guess must contain E",
  "yellow letter must be reused"
);
assertEqual(
  score.hardModeError("crane", [{ guess: "eerie", marks: marks("eerie", "there") }]),
  "Guess must contain 2 Es",
  "repeated hint count"
);

assertEqual(
  score.shareGrid([["correct", "present", "absent", "absent", "absent"]], false),
  "🟩🟨⬛⬛⬛",
  "default share colors"
);
assertEqual(
  score.shareGrid([["correct", "present", "absent", "absent", "absent"]], true),
  "🟧🟦⬛⬛⬛",
  "high contrast share colors"
);

const words = require("./words.js");
if (!Array.isArray(words.answers) || words.answers.length < 2000) {
  throw new Error("answer list too small: " + (words.answers && words.answers.length));
}
if (!Array.isArray(words.allowed) || words.allowed.length <= words.answers.length) {
  throw new Error("allowed list should be larger than answers");
}
const allowed = new Set(words.allowed);
for (const word of words.answers) {
  if (!/^[a-z]{5}$/.test(word)) throw new Error("bad answer " + word);
  if (!allowed.has(word)) throw new Error("answer missing from allowed: " + word);
}
if (new Set(words.answers).size !== words.answers.length) throw new Error("duplicate answers");

console.log("score tests passed");
console.log("answers", words.answers.length, "allowed", words.allowed.length);
