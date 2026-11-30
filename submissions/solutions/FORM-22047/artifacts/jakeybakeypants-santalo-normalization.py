#!/usr/bin/env python3
"""Exact translation regression for the Santaló-normalized Mahler product."""
import argparse
from fractions import Fraction as F
from itertools import combinations
import json
import urllib.request

DOI = "10.1093/imrn/rnr003"


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def det(a, b):
    return a[0] * b[1] - a[1] * b[0]


def area(tri):
    a, b, c = tri
    return abs(det(sub(b, a), sub(c, a))) / 2


def polar_at_origin(tri):
    """Intersect each pair of lines <v,y>=1; test all polar inequalities."""
    polar = []
    for (a, b), (c, d) in combinations(tri, 2):
        denom = a * d - b * c
        if denom:
            y = ((d - b) / denom, (a - c) / denom)
            if all(u*y[0] + v*y[1] <= 1 for u, v in tri):
                polar.append(y)
    assert len(set(polar)) == 3
    return polar


def fixture():
    tri = [(F(0), F(0)), (F(1), F(0)), (F(0), F(1))]
    center = (F(1, 3), F(1, 3))
    off_center = (F(1, 4), F(1, 4))
    a, b = ([sub(x, z) for x in tri] for z in (off_center, center))
    assert all(sub(y, x) == sub(off_center, center) for x,y in zip(a,b))
    assert area(a) == area(b) == F(1, 2)
    raw_a, raw_b = (area(t)*area(polar_at_origin(t)) for t in (a,b))
    assert (raw_a, raw_b) == (8, F(27, 4))
    # For the reference triangle, polar-area determinant expansion gives
    # product 1/(4*u*v*(1-u-v)) at an interior point (u,v).
    # AM-GM on the three positive barycentric weights summing to one
    # identifies the centroid as the unique minimizer, equivariant by translation.
    santalo_a, santalo_b = (sub(center, z) for z in (off_center, center))
    exact_a, exact_b = (
        area(t)*area(polar_at_origin([sub(x,s) for x in t]))
        for t,s in ((a,santalo_a),(b,santalo_b))
    )
    assert exact_a == exact_b == F(27,4) < raw_a
    print(f"Fixed origin: {raw_a} -> {raw_b}; Santaló: {exact_a} -> {exact_b}")
    print("[PASS] translation cannot certify a strict normalized descent")


def live():
    req = urllib.request.Request(
        f"https://api.crossref.org/works/{DOI}",
        headers={"User-Agent": "UnsolvedScience FORM-22047 reproducibility"},
    )
    with urllib.request.urlopen(req, timeout=18) as response:
        record = json.load(response)["message"]
    assert record["DOI"].casefold() == DOI.casefold()
    assert "conjecture and curvature" in record["title"][0].casefold()
    print("Crossref verified:", record["title"][0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        live()
    fixture()


if __name__ == "__main__":
    main()
