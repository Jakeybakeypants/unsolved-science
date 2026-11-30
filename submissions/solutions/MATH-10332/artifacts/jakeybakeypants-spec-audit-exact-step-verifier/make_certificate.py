#!/usr/bin/env python3
"""Turn a floating-point search result into an exact rational certificate.

    python3 make_certificate.py search_result.json certificate.json [--denominator 1000000000000]

search_result.json holds {"h": [floats in [0, 1]]} from optimize_overlap.py.  Each
height is rounded to a multiple of 1/D; the rounding is then corrected by the
largest-remainder rule (one unit at a time, never leaving [0, D]) until
2 * sum(a_i) == N * D exactly, i.e. the mass is exactly 1.  The bound written into
the certificate is whatever verify_overlap.py computes for the rounded heights, so
it is never the float value from the search.
"""
import argparse
import json
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_overlap as V  # noqa: E402


def rationalize(h, den):
    n = len(h)
    if (n * den) % 2:
        raise SystemExit("N * D must be even")
    exact = [Fraction(x) for x in h]                      # each float64 is an exact binary rational
    a = [max(0, min(den, round(x * den))) for x in exact]
    target = n * den // 2
    diff = target - sum(a)
    if abs(diff) > n:
        raise SystemExit("search result is too far from mass 1 (off by %d units of 1/D)" % diff)
    step = 1 if diff > 0 else -1
    # move the entries whose rounding went furthest the other way first
    order = sorted(range(n), key=lambda i: step * (a[i] - exact[i] * den))
    k = 0
    while diff != 0:
        i = order[k % n]
        k += 1
        if 0 <= a[i] + step <= den and 0 < a[i] < den:
            a[i] += step
            diff -= step
        if k > 10 * n:
            raise SystemExit("could not fix the mass")
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("search_result")
    ap.add_argument("certificate")
    ap.add_argument("--denominator", type=int, default=10 ** 12)
    args = ap.parse_args()
    h = json.load(open(args.search_result))["h"]
    a = rationalize(h, args.denominator)
    data = {"problem_id": "MATH-10332", "format": "erdos-min-overlap-step-v1", "n": len(a),
            "denominator": args.denominator, "numerators": a}
    res = V.verify(data)
    b = res["bound"]
    lo, hi = V.decimal_bracket(b)
    cert = {
        "problem_id": "MATH-10332",
        "format": "erdos-min-overlap-step-v1",
        "meaning": "h = numerators[i] / denominator on [2i/n, 2(i+1)/n), i = 0..n-1; 0 <= h <= 1; total mass exactly 1",
        "n": len(a),
        "denominator": args.denominator,
        "claimed_bound": "%d/%d" % (b.numerator, b.denominator),
        "claimed_bound_decimal_upper": hi,
        "argmax_shifts_in_cells": res["argmax_shifts_in_cells"],
        "numerators": a,
    }
    with open(args.certificate, "w") as fh:
        json.dump(cert, fh, separators=(",", ":"))
        fh.write("\n")
    print("wrote %s: n=%d D=%d bound in [%s, %s]" % (args.certificate, len(a), args.denominator, lo, hi))


if __name__ == "__main__":
    main()
