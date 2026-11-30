"""Exact synthetic SOC-20015 spec fixture; not a reanalysis of any participants."""
import argparse
import json
import urllib.request
from fractions import Fraction

DOI = "10.3200/socp.145.6.629-644"


def crossref():
    request = urllib.request.Request(
        f"https://api.crossref.org/works/{DOI}",
        headers={"User-Agent": "UnsolvedScience-SOC-20015-source-check/1.0"},
    )
    with urllib.request.urlopen(request, timeout=25) as response:
        work = json.load(response)["message"]
    if work["DOI"].casefold() != DOI or "blaming on learning" not in work["title"][0].casefold():
        raise ValueError("Unexpected primary-paper identity")
    print("Crossref verified:", work["title"][0])


def contrasts(cells):
    """Rows: avoid/open; columns: blame/problem solve. Equal cell weight."""
    (a, b), (c, d) = cells
    row_means = (Fraction(a + b, 2), Fraction(c + d, 2))
    col_means = (Fraction(a + c, 2), Fraction(b + d, 2))
    marginals = (row_means[1] - row_means[0], col_means[1] - col_means[0])
    simple = (c - a, d - b, b - a, d - c)
    return row_means, col_means, marginals, simple


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if not args.offline:
        crossref()

    uniform = contrasts(((4, 6), (6, 8)))
    interacting = contrasts(((7, 3), (3, 11)))
    assert uniform[:3] == interacting[:3] == ((5, 7), (5, 7), (2, 2))
    assert uniform[3] == (2, 2, 2, 2)
    assert interacting[3] == (-4, 8, -4, 8)
    assert all(x > 0 for x in uniform[2]) and all(x > 0 for x in interacting[2])
    assert all(x > 0 for x in uniform[3]) and not all(x > 0 for x in interacting[3])
    print("Same marginal means/contrasts:", uniform[:3])
    print("Different conditional contrasts:", uniform[3], interacting[3])
    print("[PASS] exact factorial acceptance counterexample")


if __name__ == "__main__":
    main()
