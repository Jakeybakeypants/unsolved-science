"""Exact finite-domain control for the Chatterjea inequality."""
import argparse
from itertools import combinations_with_replacement, product
import json
import urllib.request

DOI = "10.1016/j.ajmsc.2018.02.001"


def exact_check():
    points = range(3)
    pairs = list(combinations_with_replacement(points, 2))
    triples = list(product(points, repeat=3))
    maps = list(product(points, repeat=3))
    valid_spaces = 0
    contractions = 0
    for values in product(range(3), repeat=len(pairs)):
        m = {(i, j): v for (i, j), v in zip(pairs, values)}
        m.update({(j, i): v for (i, j), v in list(m.items())})
        gap = {(i, j): m[i, j] - min(m[i, i], m[j, j]) for i, j in m}
        if any(gap[i, j] < 0 or (i != j and m[i, i] == m[i, j] == m[j, j])
               for i, j in m):
            continue
        if any(gap[i, j] > gap[i, z] + gap[z, j] for i, j, z in triples):
            continue
        valid_spaces += 1
        for t in maps:
            if any(3 * m[t[i], t[j]] > m[i, t[j]] + m[t[i], j] for i, j in m):
                continue
            contractions += 1
            fixed = [i for i in points if t[i] == i]
            assert len(fixed) == 1
            assert all(t[t[t[i]]] == fixed[0] for i in points)
    assert valid_spaces > 0 and contractions > 0
    print(f"{valid_spaces} labeled M-metrics and {contractions} contracting pairs at k=1/3.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact_check()
    if not args.offline:
        with urllib.request.urlopen(
            f"https://api.openalex.org/works/https://doi.org/{DOI}", timeout=15
        ) as response:
            work = json.load(response)
        assert work["doi"] == f"https://doi.org/{DOI}"
        assert "asadi" in work["display_name"].lower()
        print(work["id"], work["display_name"])


if __name__ == "__main__":
    main()
