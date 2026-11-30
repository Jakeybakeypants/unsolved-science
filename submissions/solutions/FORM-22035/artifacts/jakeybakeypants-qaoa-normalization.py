#!/usr/bin/env python3
"""Exact depth-one QAOA normalization regression, not a new refutation."""
import argparse
from fractions import Fraction as F
import json
import urllib.request

DOI = "10.1103/PhysRevA.104.052419"


def cycle(n):
    return [(u, (u + 1) % n) for u in range(n)]


def cut(edges, bits):
    return sum(((bits >> u) ^ (bits >> v)) & 1 for u, v in edges)


def fixed_angle_values(n):
    edges = cycle(n)
    nbr = [{v for u, v in edges if u == w} |
           {u for u, v in edges if v == w} for w in range(n)]
    assert all(len(s) == 2 for s in nbr)
    # Wang et al. (14), beta=pi/8 and gamma=pi/4, restricted to
    # 2-regular graphs: base 1/2 + (sin gamma * cos gamma)/2 = 3/4.
    # A common neighbor contributes subtraction sin^2(2 beta)/4 = 1/8:
    # the remaining power of cos(gamma) is zero and cos(2 gamma)=0.
    triangles = [len(nbr[u] & nbr[v]) for u, v in edges]
    assert all(t in (0, 1) for t in triangles)
    score = sum(F(3, 4) - F(t, 8) for t in triangles)
    optimum = max(cut(edges, mask) for mask in range(1 << n))
    return score, score / len(edges), score / optimum


def live():
    req = urllib.request.Request(
        f"https://api.crossref.org/works/{DOI}",
        headers={"User-Agent": "UnsolvedScience FORM-22035 reproducibility"},
    )
    with urllib.request.urlopen(req, timeout=18) as response:
        record = json.load(response)["message"]
    assert record["DOI"].casefold() == DOI.casefold()
    assert "fixed-angle conjectures" in record["title"][0].casefold()
    print("Crossref verified:", record["title"][0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if not args.offline:
        live()
    triangle = fixed_angle_values(3)
    square = fixed_angle_values(4)
    tree_bound = F(3, 4)
    assert triangle == (F(15, 8), F(5, 8), F(15, 16))
    assert square == (3, F(3, 4), F(3, 4))
    assert triangle[1] < tree_bound <= triangle[2]
    assert square[1] == square[2] == tree_bound
    print("C3 (expectation, edge-normalized, optimum-normalized):", *triangle)
    print("C4 (expectation, edge-normalized, optimum-normalized):", *square)
    print("[PASS] wrong denominator gives a false refutation at p=1")


if __name__ == "__main__":
    main()
