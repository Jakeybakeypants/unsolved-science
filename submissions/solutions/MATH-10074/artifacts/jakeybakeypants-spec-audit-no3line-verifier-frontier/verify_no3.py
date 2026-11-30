#!/usr/bin/env python3
"""Exact verifier for the no-three-in-line problem (MATH-10074).

Claim checked: the given list is a set of exactly 2n distinct points of the
n x n integer grid {0..n-1} x {0..n-1} with no three on a common straight line
(any slope, not only rows/columns/diagonals).

Everything is integer arithmetic: there is no floating point anywhere.

Method (O(N^2 log N), N = 2n): for every point p, the direction to every
later point q is reduced to lowest terms with gcd and given a canonical sign;
two later points with the same reduced direction from p are collinear with p.
Every collinear triple is caught at its first point in input order.
--brute additionally tests all C(N,3) cross products (O(N^3)) as a cross-check.

Input (one of):
  verify_no3.py solution.json          {"n": 10, "points": [[x, y], ...]}
  verify_no3.py --code 'o2423670617014535'   Flammenkamp's coded form
  verify_no3.py -                      JSON on stdin
Options:
  --brute        also run the O(N^3) cross-product check
  --points K     require exactly K points instead of 2n (K <= 2n; for
                 near-miss / lower-bound claims; the default is the 2n claim)
Exit status: 0 iff valid, 1 if invalid, 2 on unreadable input.
Standard library only.
"""
import json
import sys
from math import gcd

# Flammenkamp's 90-character column alphabet (readme.html, 2026).
ALPHABET = ("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
            "#$%&@?!()[]<>{}=*+|-/~^_:;,.")
SYMMETRY_SIGNS = ".:/-ocx+*"


def decode_flammenkamp(code):
    """Coded configuration -> (n, points). First character is the symmetry
    sign; then two column characters per row, rows from top to bottom."""
    code = code.strip()
    if len(code) < 3 or code[0] not in SYMMETRY_SIGNS or len(code) % 2 == 0:
        raise ValueError("not a coded configuration")
    body = code[1:]
    n = len(body) // 2
    pts = []
    for row in range(n):
        for ch in body[2 * row:2 * row + 2]:
            col = ALPHABET.find(ch)
            if col < 0:
                raise ValueError("character %r is not in the alphabet" % ch)
            pts.append((col, row))
    return n, pts


def encode_flammenkamp(n, points, sign="."):
    rows = {}
    for x, y in points:
        rows.setdefault(y, []).append(x)
    out = [sign]
    for y in range(n):
        xs = sorted(rows.get(y, []))
        if len(xs) != 2:
            raise ValueError("row %d does not hold exactly two points" % y)
        out.extend(ALPHABET[x] for x in xs)
    return "".join(out)


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def check(n, points, required=None):
    """Return (ok, message, witness). witness is a list of offending points."""
    if not _is_int(n) or n < 1:
        return False, "n must be a positive integer", []
    if required is None:
        required = 2 * n
    if not _is_int(required) or required < 0 or required > 2 * n:
        return False, "required point count must be an integer in 0..2n", []
    if not isinstance(points, (list, tuple)):
        return False, "points must be a list", []
    pts = []
    for p in points:
        if (not isinstance(p, (list, tuple)) or len(p) != 2
                or not _is_int(p[0]) or not _is_int(p[1])):
            return False, "every point must be a pair of integers", [p]
        if not (0 <= p[0] < n and 0 <= p[1] < n):
            return False, "point outside the grid 0..n-1", [list(p)]
        pts.append((p[0], p[1]))
    if len(pts) != required:
        return False, "expected %d points, got %d" % (required, len(pts)), []
    if len(set(pts)) != len(pts):
        seen = set()
        for p in pts:
            if p in seen:
                return False, "repeated point", [list(p)]
            seen.add(p)
    for i in range(len(pts)):
        px, py = pts[i]
        first = {}
        for j in range(i + 1, len(pts)):
            dx, dy = pts[j][0] - px, pts[j][1] - py
            g = gcd(dx, dy)          # > 0 because the points are distinct
            dx //= g
            dy //= g
            if dx < 0 or (dx == 0 and dy < 0):
                dx, dy = -dx, -dy
            k = first.setdefault((dx, dy), j)
            if k != j:
                return (False, "three points on one line",
                        [list(pts[i]), list(pts[k]), list(pts[j])])
    return True, "valid: %d points, no three in line" % len(pts), []


def check_brute(n, points):
    """All triples, exact cross products. Assumes check()'s format checks."""
    pts = [tuple(p) for p in points]
    m = len(pts)
    for i in range(m):
        ax, ay = pts[i]
        for j in range(i + 1, m):
            bx, by = pts[j][0] - ax, pts[j][1] - ay
            for k in range(j + 1, m):
                if bx * (pts[k][1] - ay) - by * (pts[k][0] - ax) == 0:
                    return False, [list(pts[i]), list(pts[j]), list(pts[k])]
    return True, []


def main(argv):
    args = list(argv[1:])
    brute = "--brute" in args
    if brute:
        args.remove("--brute")
    required = None
    try:
        if "--points" in args:
            i = args.index("--points")
            required = int(args[i + 1])
            del args[i:i + 2]
        if len(args) == 2 and args[0] == "--code":
            n, points = decode_flammenkamp(args[1])
        elif len(args) == 1:
            text = sys.stdin.read() if args[0] == "-" else open(args[0]).read()
            data = json.loads(text)
            if isinstance(data, dict) and "code" in data and "points" not in data:
                n, points = decode_flammenkamp(data["code"])
                if "n" in data and data["n"] != n:
                    raise ValueError("n does not match the coded configuration")
            else:
                n, points = data["n"], data["points"]
        else:
            sys.stderr.write(__doc__)
            return 2
    except Exception as exc:                      # unreadable input
        print(json.dumps({"valid": False, "error": "unreadable input: %s" % exc}))
        return 2
    ok, message, witness = check(n, points, required)
    out = {"valid": ok, "n": n if _is_int(n) else None, "message": message}
    if ok:
        out["points"] = len(points)
        out["claim"] = ("2n points" if len(points) == 2 * n
                        else "%d points (fewer than 2n)" % len(points))
    if witness:
        out["witness"] = witness
    if ok and brute:
        bok, bw = check_brute(n, points)
        out["brute_force_agrees"] = bok
        if not bok:
            out["valid"] = ok = False
            out["message"] = "brute-force check found a collinear triple"
            out["witness"] = bw
    print(json.dumps(out))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
