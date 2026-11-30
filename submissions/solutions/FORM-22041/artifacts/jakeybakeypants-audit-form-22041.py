"""Check an integral versus fractional perfect matching fixture."""

from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations
import json
from urllib.request import urlopen


def check():
    vertices = set(range(6))
    left = set(range(3))
    edges = [frozenset(e) for e in combinations(sorted(vertices), 3)
             if len(left.intersection(e)) % 2 == 0]
    weights = {e: Fraction(1, 6) if e & left else Fraction(1, 2) for e in edges}
    loads = [sum(w for e, w in weights.items() if v in e) for v in sorted(vertices)]
    disjoint_pairs = sum(not (e & f) for e, f in combinations(edges, 2))
    assert len(edges) == 10 and loads == [1] * 6
    assert sum(weights.values()) == 2 and disjoint_pairs == 0
    print("10 edges; six unit loads; total fractional weight 2; zero disjoint pairs")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        doi = "10.1016/j.jcta.2012.02.004"
        with urlopen("https://api.openalex.org/works/https://doi.org/" + doi, timeout=15) as response:
            assert json.load(response)["doi"].lower() == "https://doi.org/" + doi
    check()
