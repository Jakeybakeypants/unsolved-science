"""Exact regression: a fractional perfect 3-matching need not be integral."""
import argparse
from fractions import Fraction
from itertools import combinations
import json
from urllib.request import Request, urlopen

DOI = "10.1016/j.jcta.2012.02.004"
VERTICES = frozenset(range(1, 7))
EDGES = tuple(map(frozenset, [(1, 2, 3), (1, 4, 5), (2, 4, 6), (3, 5, 6)]))


def check_source():
    req = Request(f"https://api.crossref.org/works/{DOI}",
                  headers={"User-Agent": "UnsolvedScience-FORM-22041/1.0"})
    with urlopen(req, timeout=12) as response:
        item = json.load(response)["message"]
    assert item["DOI"].lower() == DOI
    assert item["title"][0].casefold().startswith("large matchings in uniform hypergraphs")
    print("Crossref:", item["title"][0])


def valid_fractional(weights):
    return (len(weights) == len(EDGES) and all(0 <= w <= 1 for w in weights)
            and all(sum(w for edge, w in zip(EDGES, weights) if v in edge) == 1
                    for v in VERTICES))


def valid_integral(selected):
    if len(set(selected)) != len(selected) or not all(edge in EDGES for edge in selected):
        return False
    return all(sum(v in edge for edge in selected) == 1 for v in VERTICES)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        check_source()
    assert len(set(EDGES)) == 4 and all(len(e) == 3 and e <= VERTICES for e in EDGES)
    weights = [Fraction(1, 2)] * len(EDGES)
    assert valid_fractional(weights) and sum(weights) == 2
    candidate_pairs = tuple(combinations(EDGES, 2))
    assert len(candidate_pairs) == 6 and all(a & b for a, b in candidate_pairs)
    assert not any(valid_integral(pair) for pair in candidate_pairs)
    print("Fractional optimum 2 (perfect); integral optimum 1 (not perfect).")
    print("[PASS] exact certificate separation")


if __name__ == "__main__":
    main()
