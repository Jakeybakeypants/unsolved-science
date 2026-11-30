"""Exact midpoint weights for the Fenchel relative-boundary control."""
import argparse
from fractions import Fraction
import json
import urllib.request

DOI = "10.1023/a:1008245313867"


def exact_check():
    for scale in range(2, 9):
        small = Fraction(1, scale)
        for weight in (small, 1 - small):
            a, b = 1 - weight, weight
            p, q = (0, a), (b, b)
            midpoint = tuple((left + right) / 2 for left, right in zip(p, q))
            assert p[0] / p[1] == 0 and q[0] / q[1] == 1
            assert midpoint[0] / midpoint[1] == weight
    print("Exact midpoint controls include 1/8 and 7/8 from endpoint levels 0 and 1.")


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
        assert work["doi"].lower() == f"https://doi.org/{DOI}"
        assert "fenchel" in work["display_name"].lower()
        print(work["id"], work["display_name"])


if __name__ == "__main__":
    main()
