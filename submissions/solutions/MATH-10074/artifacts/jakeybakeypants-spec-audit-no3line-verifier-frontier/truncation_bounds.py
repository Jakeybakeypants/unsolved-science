#!/usr/bin/env python3
"""Lower bounds for the open sizes n = 75 and n = 77 from known neighbours
(MATH-10074), and a measure of how rigid those point sets are.

A no-three-in-line set stays one when an outer row and an outer column of
the grid are cut off. Cutting row 0 and column 0 from the known 2n-point
configuration for n = 76 (n = 78) therefore leaves a valid set of 148 (152)
points in the 75 x 75 (77 x 77) grid: two short of 2n.
The script builds these sets from known_solutions.json, checks them with
verify_no3 (hashing and brute force), and then asks whether they can be
repaired locally: for every empty cell it computes the least number of
points that must be removed before the cell stops being collinear with two
remaining points (searched up to 4 removals).
Writes truncation_bounds.json. Runtime: about 1 CPU-minute. No network.
"""
import json
import os
from math import gcd

import verify_no3

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 4


def lines_through(points, cell):
    """Groups of points lying on a common line through the empty cell."""
    d = {}
    for i, (x, y) in enumerate(points):
        dx, dy = x - cell[0], y - cell[1]
        g = gcd(dx, dy)
        dx //= g
        dy //= g
        if dx < 0 or (dx == 0 and dy < 0):
            dx, dy = -dx, -dy
        d.setdefault((dx, dy), []).append(i)
    return [v for v in d.values() if len(v) >= 2]


def removals_needed(groups, limit):
    """Fewest points to remove so that every line through the cell keeps at
    most one point; None if more than `limit`."""
    need = sum(len(g) - 1 for g in groups)      # the lines through one cell are disjoint
    return need if need <= limit else None


def main():
    known = {s["n"]: s for s in json.load(open(os.path.join(HERE, "known_solutions.json")))["solutions"]}
    out = {"note": "Lower bounds only. Neither set is a 2n-point configuration; n = 75 and n = 77 stay open.",
           "bounds": []}
    for big in (76, 78):
        n = big - 1
        _, pts = verify_no3.decode_flammenkamp(known[big]["code"])
        cut = sorted([x - 1, y - 1] for x, y in pts if x != 0 and y != 0)
        ok, msg, _ = verify_no3.check(n, cut, len(cut))
        bok, _ = verify_no3.check_brute(n, cut)
        taken = {tuple(p) for p in cut}
        hist = {}
        blocking_lines = []
        for a in range(n):
            for b in range(n):
                if (a, b) in taken:
                    continue
                groups = lines_through(cut, (a, b))
                blocking_lines.append(len(groups))
                k = removals_needed(groups, LIMIT)
                key = str(k) if k is not None else "more than %d" % LIMIT
                hist[key] = hist.get(key, 0) + 1
        blocking_lines.sort()
        out["bounds"].append({
            "n": n, "points": len(cut), "two_n": 2 * n, "short_of_2n_by": 2 * n - len(cut),
            "from": "known configuration for n = %d (known_solutions.json), row 0 and column 0 removed" % big,
            "valid": bool(ok and bok), "verifier_message": msg,
            "empty_cells": len(blocking_lines),
            "empty_cells_free_to_add": hist.get("0", 0),
            "lines_with_two_or_more_points_through_an_empty_cell": {
                "min": blocking_lines[0], "median": blocking_lines[len(blocking_lines) // 2],
                "max": blocking_lines[-1]},
            "points_to_remove_before_a_cell_becomes_free": dict(sorted(hist.items())),
            "point_list": cut})
    out["pass"] = all(b["valid"] for b in out["bounds"])
    with open(os.path.join(HERE, "truncation_bounds.json"), "w") as f:
        json.dump(out, f, separators=(",", ":"))
        f.write("\n")
    for b in out["bounds"]:
        print("n=%d: %d points valid=%s; free cells %d; removals needed %s" % (
            b["n"], b["points"], b["valid"], b["empty_cells_free_to_add"],
            b["points_to_remove_before_a_cell_becomes_free"]))
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
