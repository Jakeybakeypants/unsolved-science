"""Check the failure of a finite-prefix character-convergence test."""
import argparse
from fractions import Fraction
import json
import urllib.request

DOI = "10.1016/j.topol.2011.11.060"


def circle_distance(x):
    residue = x % 1
    return min(residue, 1 - residue)


def exact_check():
    for prefix in (1, 4, 16, 64):
        tolerance = Fraction(1, 1000)
        m = prefix
        while circle_distance(Fraction(1 << (prefix - 1), 3 << m)) >= tolerance:
            m += 1
        x = Fraction(1, 3 << m)
        assert all(circle_distance((1 << n) * x) < tolerance for n in range(prefix))
        first = ((1 << m) * x) % 1
        second = ((1 << (m + 1)) * x) % 1
        assert (first, second) == (Fraction(1, 3), Fraction(2, 3))
        assert (2 * second) % 1 == first
        assert all(circle_distance(Fraction(1 << n, 1 << m)) == 0
                   for n in range(m, m + 4))
    print("Four finite prefixes pass. The nonmember then stays 1/3 from zero.")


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
        assert "characterizable groups" in work["display_name"].lower()
        print(work["id"], work["display_name"])


if __name__ == "__main__":
    main()
