#!/usr/bin/env python3
"""Exact verifier for finite Heilbronn configurations (MATH-10160 record track).

Definition checked (no floating point anywhere in the decision path):

  Given n >= 3 points P_1..P_n in the plane with RATIONAL coordinates and a
  variant in {square, triangle, convex}, the value is

      H = min over all C(n,3) triples {i,j,k} of area(P_i P_j P_k) / area(R)

  where area(P_i P_j P_k) = |det(P_j - P_i, P_k - P_i)| / 2 and the region R is

    square    R = [0,1]^2, area 1.  Membership: 0 <= x <= 1 and 0 <= y <= 1.
    triangle  R = the closed right triangle with vertices (0,0), (1,0), (0,1),
              area 1/2.  Membership: x >= 0, y >= 0, x + y <= 1.  The ratio H is
              invariant under affine maps, so this is the same number as for a
              unit-area (e.g. equilateral) triangle: H = |det| exactly.
    convex    R = the convex hull of the n points themselves (the smallest
              convex region containing them, so no other convex region gives a
              larger ratio).  Its area is the exact shoelace area of the hull;
              it must be positive.  Membership is automatic.

  H is therefore "minimum triangle area when the region has area 1".
  A configuration with value H proves the lower bound  H_variant(n) >= H.
  It proves nothing about upper bounds / optimality.

Input: a JSON file {"variant": ..., "n": ..., "points": [[x, y], ...]} where
every coordinate is a STRING holding a decimal literal ("0.125", "-3", no
exponent) or a ratio of integers ("3/8").  Strings are converted with
fractions.Fraction, so the number verified is exactly the number written.
JSON numbers (floats) are rejected.  A plain text file with one "x y" pair per
line ('#' comments) is also accepted together with --variant.

Two independent exact computations are run and must agree:
  (A) fractions.Fraction arithmetic on the coordinates as given;
  (B) pure integer arithmetic after scaling all coordinates by the least
      common denominator D (dets scale by D^2), with a separately written
      gift-wrapping hull for the convex variant (A uses monotone chain).

Exit status 0 iff the configuration is valid (and, with --at-least, H >= bound;
with --expect, H == the given fraction exactly).

Standard library only.  Python >= 3.8.
"""
import argparse
import itertools
import json
import math
import re
import sys
from fractions import Fraction

VARIANTS = ("square", "triangle", "convex")
_NUM = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)$")
_RAT = re.compile(r"^[+-]?\d+/\d+$")


class Invalid(Exception):
    pass


def parse_number(s):
    if not isinstance(s, str):
        raise Invalid("coordinate %r is not a string (floats are not accepted)" % (s,))
    s = s.strip()
    if not (_NUM.match(s) or _RAT.match(s)):
        raise Invalid("coordinate %r is not a decimal literal or an integer ratio" % (s,))
    try:
        return Fraction(s)
    except ZeroDivisionError:
        raise Invalid("zero denominator in %r" % (s,))


def load(path, variant=None):
    with open(path) as fh:
        text = fh.read()
    if text.lstrip().startswith("{"):
        obj = json.loads(text)
        v = obj.get("variant", variant)
        pts = obj["points"]
        if "n" in obj and obj["n"] != len(pts):
            raise Invalid("n = %r but %d points given" % (obj["n"], len(pts)))
        points = []
        for p in pts:
            if len(p) != 2:
                raise Invalid("point %r does not have two coordinates" % (p,))
            points.append((parse_number(p[0]), parse_number(p[1])))
    else:
        v = variant
        points = []
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.replace(",", " ").split()
            if len(parts) != 2:
                raise Invalid("line %r does not have two numbers" % (line,))
            points.append((parse_number(parts[0]), parse_number(parts[1])))
    if variant is not None and v != variant:
        raise Invalid("file says variant %r, command line says %r" % (v, variant))
    if v not in VARIANTS:
        raise Invalid("variant must be one of %s" % (VARIANTS,))
    return v, points


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


# ---------------------------------------------------------------- path A
def hull_monotone(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def shoelace2(poly):
    """Twice the signed area of a polygon."""
    s = 0
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        s += a[0] * b[1] - a[1] * b[0]
    return s


def region_area2_A(variant, points):
    """Twice the region area, after checking membership (path A)."""
    if variant == "square":
        for i, (x, y) in enumerate(points):
            if not (0 <= x <= 1 and 0 <= y <= 1):
                raise Invalid("point %d is outside the unit square" % i)
        return Fraction(2), None
    if variant == "triangle":
        for i, (x, y) in enumerate(points):
            if not (x >= 0 and y >= 0 and x + y <= 1):
                raise Invalid("point %d is outside the triangle (0,0),(1,0),(0,1)" % i)
        return Fraction(1), None
    hull = hull_monotone(points)
    a2 = abs(shoelace2(hull)) if len(hull) >= 3 else 0
    if a2 <= 0:
        raise Invalid("convex hull has zero area")
    return Fraction(a2), len(hull)


def value_A(variant, points):
    a2, hv = region_area2_A(variant, points)
    best = None
    arg = None
    for i, j, k in itertools.combinations(range(len(points)), 3):
        d = abs(cross(points[i], points[j], points[k]))
        if best is None or d < best:
            best, arg = d, (i, j, k)
    return best / a2, arg, hv


# ---------------------------------------------------------------- path B
def to_integers(points):
    D = 1
    for x, y in points:
        D = D * x.denominator // math.gcd(D, x.denominator)
        D = D * y.denominator // math.gcd(D, y.denominator)
    ip = [(int(x * D), int(y * D)) for x, y in points]
    for (x, y), (X, Y) in zip(points, ip):
        assert Fraction(X, D) == x and Fraction(Y, D) == y
    return D, ip


def hull_giftwrap_area2(ip):
    """Twice the hull area by gift wrapping, integers only."""
    pts = sorted(set(ip))
    if len(pts) < 3:
        return 0
    start = pts[0]
    hull = [start]
    cur = start
    while True:
        nxt = None
        for q in pts:
            if q == cur:
                continue
            if nxt is None:
                nxt = q
                continue
            c = (nxt[0] - cur[0]) * (q[1] - cur[1]) - (nxt[1] - cur[1]) * (q[0] - cur[0])
            if c < 0:
                nxt = q
            elif c == 0:
                # collinear: keep the farther point
                dn = (nxt[0] - cur[0]) ** 2 + (nxt[1] - cur[1]) ** 2
                dq = (q[0] - cur[0]) ** 2 + (q[1] - cur[1]) ** 2
                if dq > dn:
                    nxt = q
        if nxt == start:
            break
        hull.append(nxt)
        cur = nxt
        if len(hull) > len(pts):
            raise Invalid("hull computation did not terminate")
    s = 0
    for i in range(len(hull)):
        a, b = hull[i], hull[(i + 1) % len(hull)]
        s += a[0] * b[1] - a[1] * b[0]
    return abs(s)


def value_B(variant, points):
    D, ip = to_integers(points)
    if variant == "square":
        if any(not (0 <= X <= D and 0 <= Y <= D) for X, Y in ip):
            raise Invalid("a point is outside the unit square (path B)")
        a2 = 2 * D * D
    elif variant == "triangle":
        if any(not (X >= 0 and Y >= 0 and X + Y <= D) for X, Y in ip):
            raise Invalid("a point is outside the triangle (path B)")
        a2 = D * D
    else:
        a2 = hull_giftwrap_area2(ip)
        if a2 <= 0:
            raise Invalid("convex hull has zero area (path B)")
    n = len(ip)
    xs = [p[0] for p in ip]
    ys = [p[1] for p in ip]
    best = None
    dets = []
    for i in range(n - 2):
        xi, yi = xs[i], ys[i]
        for j in range(i + 1, n - 1):
            ax, ay = xs[j] - xi, ys[j] - yi
            for k in range(j + 1, n):
                d = ax * (ys[k] - yi) - ay * (xs[k] - xi)
                if d < 0:
                    d = -d
                dets.append(d)
                if best is None or d < best:
                    best = d
    return Fraction(best, a2), dets, a2


def decimal_floor(fr, digits):
    """fr >= 0 truncated (never rounded up) to `digits` decimals, as a string."""
    q = fr.numerator * 10 ** digits // fr.denominator
    s = str(q).rjust(digits + 1, "0")
    return s[:-digits] + "." + s[-digits:]


def verify(variant, points, digits=40):
    n = len(points)
    if n < 3:
        raise Invalid("need at least 3 points")
    if len(set(points)) != n:
        raise Invalid("points are not distinct")
    va, arg, hv = value_A(variant, points)
    vb, dets, a2 = value_B(variant, points)
    if va != vb:
        raise Invalid("internal disagreement between exact paths A and B")
    if va <= 0:
        raise Invalid("three points are collinear: value is 0")
    m = min(dets)
    exact_ties = sum(1 for d in dets if d == m)
    near_ties = sum(1 for d in dets if d * 10 ** 9 <= m * (10 ** 9 + 1))
    return {
        "variant": variant,
        "n": n,
        "triples_checked": len(dets),
        "region": {"square": "[0,1]^2 (area 1)",
                   "triangle": "triangle (0,0),(1,0),(0,1) (area 1/2)",
                   "convex": "convex hull of the points"}[variant],
        "hull_vertices": hv,
        "value_fraction": "%d/%d" % (va.numerator, va.denominator),
        "value_decimal_floor": decimal_floor(va, digits),
        "min_triple": list(arg),
        "ties_exact": exact_ties,
        "ties_within_1e-9_relative": near_ties,
        "valid": True,
    }, va


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("file")
    ap.add_argument("--variant", choices=VARIANTS)
    ap.add_argument("--at-least", help="exact bound (decimal or p/q) the value must reach")
    ap.add_argument("--expect", help="exact fraction p/q the value must equal")
    ap.add_argument("--digits", type=int, default=40)
    a = ap.parse_args(argv)
    try:
        variant, points = load(a.file, a.variant)
        out, val = verify(variant, points, a.digits)
        ok = True
        if a.at_least is not None:
            b = parse_number(a.at_least)
            out["at_least"] = a.at_least
            out["at_least_met"] = val >= b
            ok = ok and val >= b
        if a.expect is not None:
            e = parse_number(a.expect)
            out["expect_met"] = val == e
            ok = ok and val == e
    except Invalid as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, indent=1))
        return 1
    print(json.dumps(out, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
