#!/usr/bin/env python3
"""Build & validate Kakuro puzzle packs. Prints JS snippet for PUZZLES."""
from __future__ import annotations
import json


def make_puzzle(pid: str, mask: list[list[str]], sol: list[list[int]]) -> dict:
    """mask: 'B' block, '.' playable. sol: digits on playable, 0 elsewhere."""
    R, C = len(mask), len(mask[0])
    cells: list[list] = []
    for r in range(R):
        row = []
        for c in range(C):
            if mask[r][c] == "B":
                # may become a clue if run starts after
                row.append("B")
            else:
                row.append(0)
        cells.append(row)

    # Convert blocks that head a run into clue cells
    for r in range(R):
        for c in range(C):
            if mask[r][c] != "B":
                continue
            a = 0
            cc = c + 1
            while cc < C and mask[r][cc] == ".":
                a += sol[r][cc]
                cc += 1
            d = 0
            rr = r + 1
            while rr < R and mask[rr][c] == ".":
                d += sol[rr][c]
                rr += 1
            if a or d:
                cells[r][c] = {"d": d, "a": a}
            else:
                cells[r][c] = "B"
    return {"id": pid, "cells": cells, "solution": sol}


def check(p: dict) -> list[str]:
    cells, sol = p["cells"], p["solution"]
    R, C = len(cells), len(cells[0])
    errs = []

    def is_clue(c):
        return isinstance(c, dict)

    def is_play(c):
        return c == 0

    for r in range(R):
        for c in range(C):
            if is_play(cells[r][c]) and not (1 <= sol[r][c] <= 9):
                errs.append(f"{p['id']} missing {r},{c}")

    for r in range(R):
        for c in range(C):
            if not is_clue(cells[r][c]):
                continue
            if cells[r][c].get("a"):
                vals, seen, ok, s = [], {}, True, 0
                cc = c + 1
                while cc < C and is_play(cells[r][cc]):
                    v = sol[r][cc]
                    vals.append(v)
                    s += v
                    if not v or v in seen:
                        ok = False
                    seen[v] = 1
                    cc += 1
                if vals and (s != cells[r][c]["a"] or not ok):
                    errs.append(f"{p['id']} across r{r}c{c} want {cells[r][c]['a']} got {s} {vals}")
            if cells[r][c].get("d"):
                vals, seen, ok, s = [], {}, True, 0
                rr = r + 1
                while rr < R and is_play(cells[rr][c]):
                    v = sol[rr][c]
                    vals.append(v)
                    s += v
                    if not v or v in seen:
                        ok = False
                    seen[v] = 1
                    rr += 1
                if vals and (s != cells[r][c]["d"] or not ok):
                    errs.append(f"{p['id']} down r{r}c{c} want {cells[r][c]['d']} got {s} {vals}")
    return errs


def playable_count(p):
    return sum(1 for row in p["cells"] for x in row if x == 0)


# ---- Puzzle definitions: mask + solution ----
# Easy: small 3–4 boards
RAW = {
    "easy": [
        (
            "e1",
            [
                "BBB",
                "B..",
                "B..",
            ],
            [
                [0, 0, 0],
                [0, 1, 3],
                [0, 2, 4],
            ],
        ),
        (
            "e2",
            [
                "BBB",
                "B..",
                "B..",
            ],
            [
                [0, 0, 0],
                [0, 9, 7],
                [0, 7, 2],
            ],
        ),
        (
            "e3",
            [
                "BBBB",
                "B...",
                "B...",
            ],
            [
                [0, 0, 0, 0],
                [0, 2, 5, 4],
                [0, 4, 9, 6],
            ],
        ),
        (
            "e4",
            [
                "BBBB",
                "B...",
                "B...",
            ],
            [
                [0, 0, 0, 0],
                [0, 1, 9, 2],
                [0, 2, 8, 3],
            ],
        ),
        (
            "e5",
            [
                "BBBB",
                "BB..",
                "B...",
                "B..B",
            ],
            [
                [0, 0, 0, 0],
                [0, 0, 2, 4],
                [0, 5, 9, 8],
                [0, 2, 5, 0],
            ],
        ),
        (
            "e6",
            [
                "BBBB",
                "B...",
                "B...",
                "B..B",
            ],
            [
                [0, 0, 0, 0],
                [0, 9, 5, 2],
                [0, 8, 4, 3],
                [0, 6, 2, 0],
            ],
        ),
        (
            "e7",
            [
                "BBBB",
                "B...",
                "B...",
                "B...",
            ],
            [
                [0, 0, 0, 0],
                [0, 1, 2, 4],
                [0, 3, 5, 6],
                [0, 4, 7, 8],
            ],
        ),
        (
            "e8",
            [
                "BBBB",
                "BB..",
                "B...",
                "B..B",
            ],
            [
                [0, 0, 0, 0],
                [0, 0, 1, 6],
                [0, 3, 8, 9],
                [0, 4, 5, 0],
            ],
        ),
    ],
    "medium": [
        (
            "m1",
            [
                "BBBB",
                "B...",
                "B...",
                "B...",
            ],
            [
                [0, 0, 0, 0],
                [0, 9, 4, 3],
                [0, 8, 5, 4],
                [0, 7, 6, 5],
            ],
        ),
        (
            "m2",
            [
                "BBBBB",
                "BB...",
                "B....",
                "B...B",
                "B..BB",
            ],
            [
                [0, 0, 0, 0, 0],
                [0, 0, 1, 9, 6],
                [0, 8, 5, 7, 3],
                [0, 2, 6, 8, 0],
                [0, 1, 4, 0, 0],
            ],
        ),
        (
            "m3",
            [
                "BBBBB",
                "B....",
                "B....",
                "B....",
            ],
            [
                [0, 0, 0, 0, 0],
                [0, 9, 8, 5, 1],
                [0, 5, 9, 8, 7],
                [0, 2, 7, 4, 3],
            ],
        ),
        (
            "m4",
            [
                "BBBBB",
                "B....",
                "B....",
                "B....",
            ],
            [
                [0, 0, 0, 0, 0],
                [0, 9, 1, 5, 2],
                [0, 8, 3, 6, 4],
                [0, 3, 7, 9, 1],
            ],
        ),
        (
            "m5",
            [
                "BBBBB",
                "B....",
                "B....",
                "B....",
                "B..BB",
            ],
            [
                [0, 0, 0, 0, 0],
                [0, 3, 8, 1, 9],
                [0, 4, 9, 2, 7],
                [0, 5, 7, 3, 6],
                [0, 1, 2, 0, 0],
            ],
        ),
        (
            "m6",
            [
                "BBBBB",
                "BB...",
                "B....",
                "B..BB",
            ],
            [
                [0, 0, 0, 0, 0],
                [0, 0, 9, 2, 5],
                [0, 8, 4, 5, 7],
                [0, 3, 2, 0, 0],
            ],
        ),
        (
            "m7",
            [
                "BBBBB",
                "B....",
                "B....",
                "B....",
                "B....",
            ],
            [
                [0, 0, 0, 0, 0],
                [0, 9, 2, 8, 4],
                [0, 8, 5, 9, 7],
                [0, 7, 1, 6, 2],
                [0, 6, 8, 1, 3],
            ],
        ),
        (
            "m8",
            [
                "BBBBBB",
                "BB....",
                "B.....",
                "B....B",
                "B...BB",
            ],
            [
                [0, 0, 0, 0, 0, 0],
                [0, 0, 3, 8, 1, 9],
                [0, 9, 5, 7, 2, 6],
                [0, 4, 6, 2, 8, 0],
                [0, 1, 2, 5, 0, 0],
            ],
        ),
    ],
    "hard": [
        (
            "h1",
            [
                "BBBBB",
                "B....",
                "B....",
                "B....",
                "B....",
            ],
            [
                [0, 0, 0, 0, 0],
                [0, 9, 2, 8, 4],
                [0, 8, 5, 9, 7],
                [0, 7, 1, 6, 2],
                [0, 6, 8, 1, 3],
            ],
        ),
        (
            "h2",
            [
                "BBBBBB",
                "B.....",
                "B.....",
                "B.....",
                "B...BB",
            ],
            [
                [0, 0, 0, 0, 0, 0],
                [0, 9, 8, 5, 1, 7],
                [0, 5, 9, 8, 7, 2],
                [0, 2, 7, 4, 3, 6],
                [0, 4, 1, 3, 0, 0],
            ],
        ),
        (
            "h3",
            [
                "BBBBBB",
                "BB....",
                "B.....",
                "B.....",
                "B...BB",
                "B..BBB",
            ],
            [
                [0, 0, 0, 0, 0, 0],
                [0, 0, 9, 2, 5, 8],
                [0, 8, 4, 5, 7, 1],
                [0, 3, 6, 1, 9, 2],
                [0, 2, 1, 4, 0, 0],
                [0, 1, 3, 0, 0, 0],
            ],
        ),
        (
            "h4",
            [
                "BBBBBB",
                "B.....",
                "B.....",
                "B.....",
                "B.....",
            ],
            [
                [0, 0, 0, 0, 0, 0],
                [0, 1, 9, 5, 8, 3],
                [0, 6, 8, 4, 9, 2],
                [0, 8, 2, 9, 1, 5],
                [0, 4, 5, 1, 7, 6],
            ],
        ),
        (
            "h5",
            [
                "BBBBBBB",
                "BB.....",
                "B......",
                "B......",
                "B....BB",
                "B...BBB",
            ],
            [
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 2, 9, 4, 8, 1],
                [0, 9, 5, 7, 1, 6, 3],
                [0, 8, 6, 2, 5, 4, 7],
                [0, 3, 4, 1, 8, 0, 0],
                [0, 1, 7, 5, 0, 0, 0],
            ],
        ),
        (
            "h6",
            [
                "BBBBBB",
                "B.....",
                "B.....",
                "BB....",
                "B.....",
                "B....B",
            ],
            [
                [0, 0, 0, 0, 0, 0],
                [0, 9, 1, 8, 4, 6],
                [0, 8, 5, 2, 7, 3],
                [0, 0, 9, 6, 1, 8],
                [0, 7, 3, 4, 5, 2],
                [0, 5, 4, 1, 9, 0],
            ],
        ),
    ],
    "expert": [
        (
            "x1",
            [
                "BBBBBBB",
                "B......",
                "B......",
                "B......",
                "B......",
                "B......",
            ],
            [
                [0, 0, 0, 0, 0, 0, 0],
                [0, 9, 8, 1, 5, 2, 7],
                [0, 5, 9, 2, 8, 4, 6],
                [0, 8, 1, 6, 4, 9, 3],
                [0, 2, 7, 4, 9, 1, 5],
                [0, 6, 4, 3, 1, 7, 8],
            ],
        ),
        (
            "x2",
            [
                "BBBBBBB",
                "BB.....",
                "B......",
                "B......",
                "B......",
                "B....BB",
                "B...BBB",
            ],
            [
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 9, 2, 8, 1, 5],
                [0, 8, 5, 7, 1, 6, 4],
                [0, 9, 6, 1, 4, 3, 8],
                [0, 3, 4, 8, 5, 7, 2],
                [0, 2, 1, 5, 7, 0, 0],
                [0, 1, 3, 4, 0, 0, 0],
            ],
        ),
        (
            "x3",
            [
                "BBBBBBBB",
                "BB......",
                "B.......",
                "B.......",
                "B.......",
                "B.....BB",
                "B....BBB",
            ],
            [
                [0, 0, 0, 0, 0, 0, 0, 0],
                [0, 0, 1, 9, 5, 8, 2, 4],
                [0, 9, 5, 7, 2, 1, 6, 3],
                [0, 8, 6, 2, 4, 5, 7, 1],
                [0, 4, 2, 8, 1, 6, 3, 9],
                [0, 1, 3, 5, 7, 9, 0, 0],
                [0, 2, 4, 1, 3, 0, 0, 0],
            ],
        ),
        (
            "x4",
            [
                "BBBBBBB",
                "B......",
                "B......",
                "BB.....",
                "B......",
                "B......",
                "B....BB",
            ],
            [
                [0, 0, 0, 0, 0, 0, 0],
                [0, 9, 1, 8, 4, 6, 2],
                [0, 8, 5, 2, 7, 3, 1],
                [0, 0, 9, 6, 1, 8, 5],
                [0, 7, 3, 4, 5, 2, 9],
                [0, 5, 4, 1, 9, 7, 3],
                [0, 2, 6, 3, 8, 0, 0],
            ],
        ),
        (
            "x5",
            [
                "BBBBBBBB",
                "B.......",
                "B.......",
                "B.......",
                "B.......",
                "B.......",
            ],
            [
                [0, 0, 0, 0, 0, 0, 0, 0],
                [0, 1, 9, 5, 8, 3, 6, 2],
                [0, 6, 8, 4, 9, 2, 1, 5],
                [0, 8, 2, 9, 1, 5, 4, 7],
                [0, 4, 5, 1, 7, 6, 9, 3],
                [0, 2, 3, 6, 4, 8, 7, 1],
            ],
        ),
        (
            "x6",
            [
                "BBBBBBB",
                "BB.....",
                "B......",
                "B......",
                "BB.....",
                "B......",
                "B.....B",
            ],
            [
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 3, 8, 1, 9, 5],
                [0, 9, 5, 7, 2, 6, 4],
                [0, 8, 6, 2, 4, 1, 7],
                [0, 0, 9, 1, 5, 3, 8],
                [0, 4, 1, 5, 7, 2, 6],
                [0, 2, 4, 3, 8, 5, 0],
            ],
        ),
    ],
}


def main():
    bank = {}
    all_errs = []
    for diff, items in RAW.items():
        bank[diff] = []
        for pid, mask_rows, sol in items:
            mask = [list(row) for row in mask_rows]
            p = make_puzzle(pid, mask, sol)
            e = check(p)
            n = playable_count(p)
            print(("OK" if not e else "BAD"), diff, pid, f"cells={n}")
            all_errs.extend(e)
            bank[diff].append(p)
    print("---")
    if all_errs:
        print("\n".join(all_errs))
        return 1
    print("ALL OK")
    out = ROOT_OUT = __import__("pathlib").Path(__file__).resolve().parents[1] / "scripts" / "_kakuro_bank.json"
    out.write_text(json.dumps(bank, indent=2), encoding="utf-8")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
